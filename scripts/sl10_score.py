"""Score sealed deliveries independently of automatic graph construction."""

from collections import defaultdict
from hashlib import sha256
import json


def covers(alternatives, pool):
    return any(group and set(group) <= pool for group in alternatives)


def candidate_records(refs, bound):
    return {k: sorted(bound.get(k, ())) for group in refs for k in group}


def native_view(registry):
    """Reversible, source-only lookup. No expected value, claim ID or fixture input."""
    from extraction.native_evidence import bind

    cells = {}
    rows = {}
    for base, grid in registry.index["tables"].items():
        for entry in grid["entries"]:
            column = entry["column"]
            headers = grid["headers"][column : column + len(entry["cells"])]
            ids = entry["cells"] + [i for col in headers for i in col]
            key = (base, entry["row"], column)
            try:
                evidence = {
                    i: bind(
                        registry.index,
                        registry.items[base]["page"],
                        dict(
                            key=f"{base}::{i}", quote=grid["cells"][i]["text"], offset=0
                        ),
                    )
                    for i in ids
                }
            except ValueError:
                continue
            rows[key] = dict(
                headers=[[grid["cells"][i]["text"] for i in col] for col in headers],
                values=[grid["cells"][i]["text"] for i in entry["cells"]],
                heading=grid.get("heading"),
                locators=list(evidence.values()),
            )
            for ref in evidence.values():
                cells[ref["key"]] = ref
    return cells, rows


def compare(f, registry, packets, cells):
    def read(name):
        return json.loads(f[name].read_bytes())

    mapping = read("map.json")
    passages = read("passages.json")
    site = {ref: pid for pid, p in passages.items() for ref in p["refs"]}
    bound = defaultdict(set)
    for rid, locs in registry.bound.items():
        for c in locs:
            bound[c["key"]].add(rid)
    bound = dict(bound)
    available = bound.keys() | cells.keys()
    raw = read("runs.json")
    lookup = {(r["id"], r["arm"]): r for r in raw if r["trial"] == 0}
    ledger = read("ledger")
    expected = defaultdict(dict)
    evidence = read("source")["evidence"]
    for version in ledger["versions"].values():
        for g in version["resolved_groups"]:
            for passage in g["passages"]:
                data = json.dumps(
                    evidence[passage["evidence_id"]], sort_keys=True, ensure_ascii=False
                )
                assert sha256(data.encode()).hexdigest() == passage["payload_sha256"]
            expected[g["case"]][g["group"]] = {p["evidence_id"] for p in g["passages"]}
    out = {}
    for q, item in read("benchmark/evaluation.json").items():
        name = item["id"]
        if name not in expected:
            continue
        assert name not in out and len(item["groups"]) == len(expected[name])
        g, a = [lookup[q, x] for x in ("gold", "auto")]
        assert g["rank"] == a["rank"]
        pools = {x: {h[0] for h in r["hits"]} for x, r in [("gold", g), ("auto", a)]}
        pools["H"] = packets["H"][q]
        reviewed = packets["L"][q]
        rows = []
        for n, options in enumerate(item["groups"], 1):
            assert expected[name][n] in [set(opt) for opt in options]
            refs = [{k for i in opt for k in mapping[i]} for opt in options]
            assert all(mapping[i] for opt in options for i in opt)
            units = [{site[k] for k in group} for group in refs]
            flags = {k: covers(units, pool) for k, pool in pools.items()}
            flags["L"] = covers(options, reviewed)
            flags["bound"] = covers(refs, bound.keys())
            flags["with_rows"] = covers(refs, available)
            flags["H_bound"] = any(
                group and all(k in bound and site[k] in pools["H"] for k in group)
                for group in refs
            )
            flags["H_rows"] = any(
                group
                and all(
                    (k in bound or k in cells) and site[k] in pools["H"] for k in group
                )
                for group in refs
            )
            gaps = [
                {
                    k: registry.index["tables"]
                    .get(k.partition("::")[0], {})
                    .get("issues", [])
                    for k in group
                    if k not in bound and k not in cells
                }
                for group in refs
            ]
            rows.append(
                dict(
                    gaps=gaps,
                    group=n,
                    flags=flags,
                    alternatives=options,
                    missing_H=[sorted(group - pools["H"]) for group in units],
                    missing_L=[sorted(set(o) - reviewed) for o in options],
                    unbound=[sorted(group - bound.keys()) for group in refs],
                    candidates=candidate_records(refs, bound),
                )
            )
        out[name] = rows
    assert (
        out.keys() == expected.keys()
        and len(out) == 19
        and sum(map(len, out.values())) == 97
    )
    return out


def totals(out):
    rows = [row["flags"] for case in out.values() for row in case]
    by_arm = {
        k: [
            sum(r[k] for r in rows),
            sum(all(r["flags"][k] for r in case) for case in out.values()),
        ]
        for k in rows[0]
    }
    changes = {}
    for old, new in [("gold", "auto"), ("L", "H")]:
        changes[new] = dict(
            gains=sum(r[new] and not r[old] for r in rows),
            losses=sum(r[old] and not r[new] for r in rows),
        )
    losses = [r for r in rows if r["L"] and not r["H"]]
    return dict(
        arms=by_arm,
        changes=changes,
        available_losses=sum(r["with_rows"] for r in losses),
        bound_losses=sum(r["bound"] for r in losses),
    )


def support(f, registry, cells):
    source = json.loads(f["source"].read_bytes())
    mapping = json.loads(f["map.json"].read_bytes())
    assert (
        source["graph_sha256"] == json.loads(f["ledger"].read_bytes())["graph_sha256"]
    )
    by_key = defaultdict(set)
    for rid, cites in registry.bound.items():
        for c in cites:
            by_key[c["physical"], c["key"]].add(rid)
    result = {}
    for c in source["claims"]:
        if c["owner_file"] not in ("srd-mira-gold.json", "srd-sleep-gold.json"):
            continue
        witnesses = []
        for x in c["support"]:
            keys = mapping.get(x["evidence_id"], [])
            found = {k: sorted(by_key[x["pdf_page"], k]) for k in keys}
            row_keys = [
                k for k in keys if k in cells and cells[k]["physical"] == x["pdf_page"]
            ]
            witnesses.append(
                dict(
                    ref=x,
                    row_keys=row_keys,
                    records=found,
                    covered=bool(keys) and all(found.values()),
                )
            )
        result[c["node"]["id"]] = dict(
            file=c["owner_file"],
            fields=sorted(c["node"]),
            witnesses=witnesses,
            supported=any(w["covered"] for w in witnesses),
        )
    return result


def topology(f, fields):
    """Upper bound only. A directed passage pair cannot prove the predicate."""
    source = json.loads(f["source"].read_bytes())
    site = {
        k: pid
        for pid, p in json.loads(f["passages.json"].read_bytes()).items()
        for k in p["refs"]
    }
    links = {
        (a, b)
        for a, b, tags in json.loads(f["auto.json"].read_bytes())["links"]
        if "relation" in tags
    }

    def endpoints(name):
        return {
            site[k]
            for w in fields[name]["witnesses"]
            for k in w["records"]
            if k in site
        }

    report = []
    for entry in source["relations"]:
        edge = entry["edge"]
        left, right = edge["subject"], edge["object"]
        if (
            left not in fields
            or right not in fields
            or edge["predicate"] == "supported_by"
        ):
            continue
        assert endpoints(left) and endpoints(right)
        pairs = {(a, b) for a in endpoints(left) for b in endpoints(right)}
        report.append(
            dict(
                edge=edge,
                distinct_pairs=sum(a != b for a, b in pairs),
                owner=entry["graph_file"],
                shared=any(a == b for a, b in pairs),
                forward=sorted(links & pairs),
                reverse=sorted(links & {(b, a) for a, b in pairs}),
            )
        )
    return report
