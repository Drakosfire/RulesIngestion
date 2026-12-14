"""Source evidence for claim review. No rule interpretation or graph admission."""
from collections import defaultdict
from graphlib import TopologicalSorter, CycleError
from hashlib import sha256
import re
import json
from pathlib import Path

from extraction.table_candidates import candidates as table_candidates
from extraction.native_grid import bounds, members
from extraction.native_source import HEADINGS, usable, load, overlaps


def enrich(index, structure=None):
    """Attach physical witnesses. Preserve disputed relations as candidates only."""
    if structure is not None and structure["source"] != index["source"]:
        raise ValueError("Structure for a different source")
    structure = structure or {}
    items = index["items"]
    positions = {key: n for n, key in enumerate(items)}
    uncertain = set(structure.get("uncertain", []))
    before = defaultdict(list)
    for left, right in structure.get("continuations", []):
        if (left in items and right in items and positions[left] < positions[right]
                and usable(items[left]) and usable(items[right])
                and items[left]["kind"] not in HEADINGS and items[right]["kind"] not in HEADINGS
                and 0 <= items[right]["page"] - items[left]["page"] <= 1):
            before[right].append(left)
    for key, row in items.items():
        path = structure.get("paths", {}).get(key, row["path"])
        candidates = [h for h in path if h in items and positions[h] < positions[key]
                      and items[h]["kind"] in HEADINGS and usable(items[h])
                      and items[h]["page"] <= row["page"]]
        row["headings"] = list(dict.fromkeys(candidates))
        row["parent"] = None
        row["owner"] = None
        row["governing_candidates"] = []
        if key not in uncertain and usable(row):
            row["governing_candidates"] = [
                h for h in row["headings"]
                if items[h]["text"].casefold() in row["text"].casefold()
                and items[h]["container"] == row["container"]]

        row["continuations"] = list(dict.fromkeys(before[key]))
        if (key not in uncertain and candidates and path == candidates
                and positions[candidates[-1]] == max(positions[h] for h in candidates)):
            h = candidates[-1]
            if (items[h]["container"] == row["container"] and items[h]["page"] == row["page"]
                    and overlaps(items[h], row) and row["path"] and h == row["path"][-1]):
                row["parent"] = h
        # Parentage never establishes a semantic owner. In particular an
        # uninterrupted native text item can cross unrelated printed panels.
    for key, grid in index["tables"].items():
        grid["note_candidates"] = []
        if not grid["entries"]:
            continue
        title = items[grid["heading"]]["text"].casefold()
        labels = {grid["cells"][i]["text"] for col in grid["headers"] for i in col}
        named, related = [], []
        for other in index["pages"][items[key]["page"]]:
            note = items[other]
            if note["kind"] != "text" or not usable(note):
                continue
            text = note["text"].casefold()
            if title in text:
                named.append(other)
            elif sum(bool(re.search(r"\b"+re.escape(x.casefold())+r"\b", text))
                     for x in labels if len(x) > 3) >= 2:
                related.append(other)
        grid["note_candidates"] = named + related
        for entry in grid["entries"]:
            entry["fields"] = [
                dict(key=f"{key}::{i}", headers=grid["headers"][entry["column"]+j],
                     slices=members(grid["cells"][i]["text"]))
                for j, i in enumerate(entry["cells"])]
    index["table_candidates"] = table_candidates(index)
    return index


def bind(index, page, evidence):
    """Resolve an exact native quote. Offsets are relative to its text or cell."""
    key = evidence["key"]
    if not isinstance(key, str):
        raise ValueError("Invalid reference")
    base, marker, suffix = key.partition("::")
    row = index["items"][base]
    if row["held"] or type(page) is not int or row["page"] != page:
        raise ValueError("Unproven physical page or span")
    text = row["text"]
    locator = dict(source=index["source"], key=key, physical=page, printed=row["printed"])
    if marker:
        if not suffix.isascii() or not suffix.isdecimal() or str(int(suffix)) != suffix:
            raise ValueError("Invalid cell")
        grid = index["tables"][base]
        if any(issue in ("invalid_span", "invalid_dimensions", "overlap", "ambiguous_table_page")
               for issue in grid["issues"]):
            raise ValueError("Unproven cell location")
        cell = grid["cells"][int(suffix)]
        text = cell["text"]
        locator["bounds"] = bounds(cell)
    elif row["kind"] == "table":
        raise ValueError("Cell address required")
    quote = evidence["quote"]
    if not isinstance(quote, str) or not quote.strip():
        raise ValueError("Missing quote")
    start = evidence.get("offset")
    if start is None:
        start = text.find(quote)
        if text.find(quote, start+1) >= 0:
            raise ValueError("Ambiguous quote")
    if type(start) is not int or start < 0 or not text.startswith(quote, start):
        raise ValueError("Quote mismatch")
    raw = quote.encode()
    byte = len(text[:start].encode())
    locator.update(chars=[start, start+len(quote)], utf8=[byte, byte+len(raw)],
                   sha256=sha256(raw).hexdigest())
    return locator


def reconcile(index, packet):
    """Resolve references within one physical page without mutating assertions.

    A caller assigns local claim IDs and supplies links separately from prose.
    A rejected dependency invalidates only its dependents.
    """
    if type(packet["page"]) is not int or packet["page"] not in index["pages"]:
        raise ValueError("Unknown physical page")
    if packet["source"] != index["source"]:
        raise ValueError("Proposals for a different source")
    valid, rejected, dependencies = {}, {}, {}
    for key, record in packet["records"].items():
        try:
            if not isinstance(record, dict) or not record["evidence"]:
                raise ValueError("Missing evidence")
            refs = record.get("refs", [])
            if not isinstance(refs, list) or not all(isinstance(t, str) for t in refs):
                raise ValueError("Invalid references")
            citations = [bind(index, packet["page"], e) for e in record["evidence"]]
            dependencies[key] = set(refs)
            valid[key] = dict(citations=citations, closure=[])
        except (ValueError, KeyError, TypeError, IndexError) as error:
            rejected[key] = str(error)
    sorter = TopologicalSorter(dependencies)
    try:
        sorter.prepare()
    except CycleError:
        pass  # Consume the acyclic portion first.
    completed = set()
    while sorter.is_active():
        batch = sorter.get_ready()
        for key in batch:
            if key not in valid:
                continue
            links = dependencies[key]
            if not links <= completed:
                rejected[key] = "Missing or rejected dependency"
                continue
            valid[key]["closure"] = sorted(links.union(*(valid[t]["closure"] for t in links)))
            completed.add(key)
        sorter.done(*batch)
    for key in valid.keys() - completed:
        rejected.setdefault(key, "Cyclic dependency")
        del valid[key]
    # Alert once per grid or text unit. A citation does not certify completeness.
    cited = {loc["key"] for value in valid.values() for loc in value["citations"]}
    alerts = []
    for key in index["pages"].get(packet["page"], []):
        item = index["items"][key]
        if key in index["tables"]:
            grid = index["tables"][key]
            if grid["issues"]:
                alerts.append(dict(kind="structural", key=key))
            missing = [i for i, c in enumerate(grid["cells"])
                       if c["text"].strip() and f"{key}::{i}" not in cited]
            if missing:
                alerts.append(dict(kind="uncited", key=key, cells=missing))
        elif item["kind"] not in HEADINGS and item["text"].strip() and key not in cited:
            alerts.append(dict(kind="prose", key=key))
    return dict(bound=valid, rejected=rejected, alerts=alerts)


def construct(docling_json, book, version, printed=None, structure=None):
    return enrich(load(docling_json, book, version, printed), structure)


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("metadata", type=Path, help="JSON with book, version and optional printed labels")
    parser.add_argument("output", type=Path)
    parser.add_argument("--structure", type=Path)
    parser.add_argument("--packets", type=Path, help="Optional JSON list of source-pinned packets")
    args = parser.parse_args()
    index = construct(args.export, **json.loads(args.metadata.read_bytes()),
                      structure=json.loads(args.structure.read_bytes()) if args.structure else None)
    result = dict(index=index)
    if args.packets:
        result["reviews"] = [dict(page=p["page"], records=p["records"], **reconcile(index, p))
                             for p in json.loads(args.packets.read_bytes())]
    with args.output.open("x", encoding="utf8") as f:
        json.dump(result, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
