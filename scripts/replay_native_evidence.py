"""Offline paired witness comparison. Run as python -m scripts.replay_native_evidence."""
import argparse
import importlib.util
import os
import sys
from collections import defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import resource
import statistics
from time import perf_counter

from extraction.native_source import build
from extraction.native_evidence import bind, enrich, reconcile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(folder, name):
    return json.loads((folder / f"{name}.json").read_bytes())


def check_manifest(folder):
    require(sha256((folder / "pins.json").read_bytes()).hexdigest() ==
            "7f04fe6b711b9d291192ff2e5b3ceb0b62273efb51edf33d33232277f57eefef",
            "Changed 2L baseline")
    pins = read(folder, "pins")
    for name in ("doc", "lines", "structure", "document", "aligned", "paired", "grids",
                 "alerts", "queue", "timing", "evidence", "A", "B", "C", "D"):
        file = folder / f"{name}.json"
        require(sha256(file.read_bytes()).hexdigest() == pins[file.name], file.name)


def packets(records, lines, source):
    grouped = defaultdict(dict)
    for key, record in records.items():
        if record["reject"]:
            continue
        page = int(key.split(".")[0])
        evidence = []
        for item in record["evidence"]:
            n = item["line"]
            require(type(n) is int and 1 <= n <= len(lines[str(page)]), key)
            address, _, text = lines[str(page)][n-1]
            require(item["quote"] in text, key)
            evidence.append(dict(key=address, quote=item["quote"]))
        body = {k: v for k, v in record.items() if k not in ("evidence", "verified", "reject")}
        refs = [f"{page:03}.{int(i)-1:02}" for i in re.findall(r"@(\d+)", str(body))]
        grouped[page][key] = dict(assertion=body, refs=refs, evidence=evidence)
    return [dict(records=r, page=p, source=source) for p, r in sorted(grouped.items())]


def run(folder, annotated):
    start = perf_counter()
    timings = {}
    raw = (folder / "doc.json").read_bytes()
    doc = json.loads(raw)
    digest = sha256(raw).hexdigest()
    del raw
    timings["decode"] = perf_counter()-start
    index = build(doc, **read(folder, "document"), export_hash=digest, timings=timings)
    del doc
    tick = perf_counter()
    enrich(index, read(folder, "structure") if annotated else None)
    timings["context"] = perf_counter()-tick
    lines = read(folder, "lines")
    results = {}
    alerts = {}
    elapsed = defaultdict(float)
    for arm in "ABCD":
        bound = {}
        alerts[arm] = []
        for packet in packets(read(folder, arm), lines, index["source"]):
            tick = perf_counter()
            result = reconcile(index, packet)
            elapsed[packet["page"]] += perf_counter()-tick
            require(not result["rejected"], str(result["rejected"])[:250])
            bound.update(result["bound"])
            alerts[arm].extend(result["alerts"])
        results[arm] = bound
    timings["bind"] = sum(elapsed.values())
    timings["integrated"] = perf_counter()-start
    times = sorted(elapsed.values())
    return index, results, dict(alerts=alerts, seconds=timings, pages=len(index["pages"]),
                                pages_per_second=len(index["pages"])/timings["integrated"],
                                bind_ms=[1000*statistics.median(times),
                                         1000*times[math.ceil(.95*len(times))-1]],
                                peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def verify_grids(index, expected):
    rows = set()
    for key, old in expected.items():
        grid = index["tables"][key]
        if isinstance(old, str):
            require(not grid["entries"] and grid["issues"], key)
            continue
        p, _, heading, title = old["owner"]
        require(index["items"][key]["page"] == p and grid["heading"] == heading, key)
        require(index["items"][heading]["text"] == title, key)
        require(grid["headers"] == old["headers"], key)
        for page, _, note, text in old["notes"]:
            require(note in grid["note_candidates"] and index["items"][note]["text"] == text
                    and index["items"][note]["page"] == page, key)
        for row, fact in zip(grid["entries"], old["facts"], strict=True):
            identity = f"{key}:{row['row']}:{row['column']}"
            require(identity == fact["id"], identity)
            require([v["key"] for v in row["fields"]] == fact["addresses"], identity)
            for field, n, (header, text, line) in zip(row["fields"], row["cells"],
                                                     fact["fields"], strict=True):
                labels = [grid["cells"][h]["text"] for h in field["headers"]]
                require(" / ".join(labels) == header and grid["cells"][n]["text"] == text,
                        identity)
                require([list(v) for v in field["slices"]] ==
                        [v[:2] for v in fact["members"][str(line)]], identity)
            rows.add(identity)
    return rows


def verify_record(index, record, old):
    require(record["closure"] == old["closure"], "Changed reference closure")
    for loc, (_, span, full) in zip(record["citations"], old["local"], strict=True):
        address, a, b, digest = span
        require((loc["key"], loc["utf8"], loc["sha256"]) == (address, [a,b], digest),
                address)
        key, _, suffix = address.partition("::")
        text = (index["tables"][key]["cells"][int(suffix)]["text"] if suffix
                else index["items"][key]["text"])
        require(text == full, address)
    for k, path in old["paths"].items():
        candidates = iter(index["items"][k]["headings"])
        for page, _, h, text in path:
            if (h not in candidates or index["items"][h]["page"] != page
                    or index["items"][h]["text"] != text):
                return False
    return True


def compare(folder, index, results):
    # Judgments first enter here, after production code has returned all records.
    aligned, paired, witnesses = [read(folder, name) for name in ("aligned", "paired", "evidence")]
    rows = verify_grids(index, read(folder, "grids"))
    ledger = {}
    for arm, records in results.items():
        require(records.keys() == witnesses[arm].keys(), "Changed record set")
        paths = {k: verify_record(index, v, witnesses[arm][k]) for k, v in records.items()}
        require(aligned[arm].keys() == paired[arm].keys(), "Changed claim IDs")
        ledger[arm] = {}
        for uid, unit in paired[arm].items():
            before = aligned[arm][uid]
            require(before["atomic"] == unit["before"], uid)
            proof = unit["evidence"]
            if unit["before"]:
                present = all(f"{uid[:3]}.{int(n):02}" in records
                              for n in before["match"].split("+"))
            elif proof and "grid" in proof:
                present = bool(proof["rows"]) and set(proof["rows"]) <= rows
            elif proof:
                refs = proof.get("records", [proof["record"]])
                present = all(k in records and (proof["stage"] != "path" or paths[k])
                              for k in refs)
            else:
                present = False
            ledger[arm][uid] = dict(supported=bool(unit["after"] and present),
                                    lost=bool(unit["after"] and not present),
                                    evidence_only=bool(present and not unit["after"]))
    return ledger


def policy():
    root = os.environ.get("DUNGEON_RESEARCH_ROOT")
    if not root or not Path(root).is_absolute():
        raise ValueError("Set DUNGEON_RESEARCH_ROOT to the trusted OverMind checkout")
    path = Path(root) / "Research/preflight/gate.py"
    spec = importlib.util.spec_from_file_location("research_preflight", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def measure(index, results):
    """Check live native records without consulting reviewed witnesses."""
    tables = [g for g in index["tables"].values() if g["entries"]]
    items = index["items"]
    paths = sum(any(h not in row["path"] and items[h]["text"].strip()
                    for h in row["headings"]) for row in items.values())
    citations = 0
    require(set(results) == set("ABCD"), "Missing paired arm")
    for arm, records in results.items():
        require(records, f"No bound records in {arm}")
        for record in records.values():
            require(record["citations"], "Uncited bound record")
            for loc in record["citations"]:
                key, _, suffix = loc["key"].partition("::")
                text = (index["tables"][key]["cells"][int(suffix)]["text"] if suffix
                        else items[key]["text"])
                a, b = loc["chars"]
                evidence = dict(key=loc["key"], offset=a, quote=text[a:b])
                require(bind(index, loc["physical"], evidence) == loc, "Citation mismatch")
                citations += 1
    return dict(grids=len(tables), rows=sum(len(g["entries"]) for g in tables),
                headers=sum(bool(col) for g in tables for col in g["headers"]),
                physical_citations=citations, bound_arms=len(results), recovered_paths=paths)


def preflight(args, construct):
    gate = policy()
    folder = Path(__file__).resolve().parents[1] / "extraction"
    modules = {
        "native_source": "2084640eb539a1dbfcc10976116a061be17265798ef8bcc840d03af022e2172d",
        "native_evidence": "c5698ae10deee1e641fad3a47b29074cf35ee969f3c0526e400856b8ba76f8f2",
        "native_grid": "b5423f47ba576a5784198bdd696f14ba98677d8706771a46cf7e4593a4a90e13",
        "table_candidates": "e4827e94ae9c832c020edf30f2c84d92df900a25267405e25699d1d603c32bcd",
    }
    for name, expected in modules.items():
        require(gate.digest(folder / f"{name}.py") == expected,
                f"Review changed implementation before replay: {name}")
    check_manifest(args.folder)
    frozen = dict(inputs=gate.digest(args.folder / "pins.json"),
                  evaluation=gate.digest(args.folder / "paired.json"), writer="off")
    actual = dict(grid="native", citations="rebound",
                  structure="absent" if args.native_only else "4F")
    return gate.experiment("native-evidence", args.plan, args.evidence,
                           actual, frozen, check=args.check, construct=construct)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--native-only", action="store_true")
    args = parser.parse_args(argv)
    if args.check == bool(args.output):
        parser.error("Supply either --check or a new output path")
    built = None

    def construct():
        nonlocal built
        built = run(args.folder, not args.native_only)
        observed = measure(*built[:2])
        if args.native_only:
            require(not observed["recovered_paths"], "Unexpected recovered paths in native-only")
        return observed

    with preflight(args, construct) as receipt:
        if args.check:
            print("Plan only. Construction has not been verified.")
            return
        print("Preflight receipt", receipt, file=sys.stderr)
        replay(args, *built)


def replay(args, index, results, stats):
    ledger = compare(args.folder, index, results)
    frozen = read(args.folder, "queue")
    stats["review"] = {}
    for a, current in stats.pop("alerts").items():
        keys = {(v["key"], v["kind"]) for v in current}
        prior = {(v["key"], v["kind"]) for v in frozen[a]}
        stats["review"][a] = dict(count=len(keys), added=len(keys-prior), dropped=len(prior-keys))
    stats["arms"] = {a: {k: sum(x[k] for x in rows.values())
                          for k in ("supported", "lost", "evidence_only")}
                     for a, rows in ledger.items()}
    with args.output.open("x") as f:
        json.dump(dict(stats=stats, ledger=ledger), f, sort_keys=True)
    print(json.dumps(stats))
    if not args.native_only:
        require(not any(v["lost"] for v in stats["arms"].values()), "Lost reviewed support")


if __name__ == "__main__":
    main()
