"""Construct a source-only index from a saved Docling export in native reading order."""
from collections import defaultdict
import hashlib
import json
from time import perf_counter
from pathlib import Path

from extraction.native_grid import project

HEADINGS = {"section_header", "title"}


def occurrences(doc):
    index = {}
    for family in ("texts", "pictures", "tables", "groups", "key_value_items", "form_items"):
        for item in doc.get(family, []):
            key = item["self_ref"]
            if key in index:
                raise ValueError("Duplicate item reference")
            index[key] = item
    stack = list(reversed(doc["body"]["children"]))
    seen = set()
    while stack:
        key = stack.pop()["$ref"]
        if key in seen:
            raise ValueError("Repeated body reference")
        seen.add(key)
        item = index[key]
        stack.extend(reversed(item.get("children", [])))
        if item.get("label") in ("page_header", "page_footer"):
            continue
        for i, proof in enumerate(item.get("prov", [])):
            yield f"{key}@{i}", item, proof


def overlaps(left, right):
    a, b = left["box"], right["box"]
    return bool(a and b and min(a["r"], b["r"]) > max(a["l"], b["l"]))


def usable(row):
    return not row["held"] and bool(row["text"].strip())


def build(doc, book, version, export_hash, printed=None, timings=None):
    if not book or not version or not export_hash:
        raise ValueError("Source identity required")
    printed = printed or {}
    started = perf_counter()
    projection = 0.0
    items, tables, pending = {}, {}, {}
    pages = defaultdict(list)
    headings = []
    by_ref = defaultdict(list)
    for key, item, proof in occurrences(doc):
        p = proof["page_no"]
        if type(p) is not int or p < 1 or str(p) not in doc["pages"]:
            raise ValueError("Unverified physical page")
        label = item["label"]
        text = item.get("text", "")
        a, b = proof["charspan"]
        # Docling may express a full item span against the original,
        # longer spelling. Never guess a boundary inside transformed text.
        original = item.get("orig", text)
        held = False
        if text != original:
            if len(item["prov"]) == 1 and a == 0 and b == len(original):
                b = len(text)
            else:
                held = True
        if text and not 0 <= a <= b:
            raise ValueError(f"Invalid character span at {key}")
        if len(item["prov"]) > 1 and any(
                end["charspan"][1] > len(text) for end in item["prov"]):
            held = True
        parent = item.get("parent", {}).get("$ref")
        row = dict(page=p, held=held or b > len(text), printed=printed.get(str(p)), span=[a, b], text=text[a:b],
                   box=proof.get("bbox"), container=parent, kind=label)
        if label in HEADINGS:
            level = item.get("level", 1)
            while headings and headings[-1][0] >= level:
                headings.pop()
        row["path"] = [h for _, h in headings]
        if label in HEADINGS:
            headings.append((level, key))
        prior = pages[p][-1] if pages[p] else None
        pages[p].append(key)
        items[key] = row
        by_ref[item["self_ref"]].append(key)
        if label != "table":
            continue
        # A title on a previous page or in an unrelated column is insufficient.
        heading = None
        earlier = None
        if prior and items[prior]["container"] == parent:
            if (items[prior]["kind"] in HEADINGS and usable(items[prior])
                    and overlaps(items[prior], row)):
                heading = prior
            elif prior in tables and tables[prior]["heading"]:
                earlier = tables[prior]
        tick = perf_counter()
        grid = project(item, earlier)
        projection += perf_counter() - tick
        if earlier and grid.get("signature") and grid["signature"] == earlier.get("signature"):
            grid["continued_header"] = prior
        grid.update(source=key, heading=heading, attachments={})
        if len(item["prov"]) != 1:
            grid["issues"].append("ambiguous_table_page")
        if not heading:
            grid["issues"].append("unresolved_heading")
        pending[key] = item
        tables[key] = grid
    for key, item in pending.items():
        grid = tables[key]
        for kind in ("captions", "footnotes", "references"):
            refs = [entry["$ref"] for entry in item.get(kind, [])]
            grid["attachments"][kind] = [k for ref in refs for k in by_ref[ref]]
            if any(not by_ref[ref] or any(not usable(items[k]) for k in by_ref[ref])
                   for ref in refs):
                grid["issues"].append("missing_" + kind)
        if grid.get("continued_header") and grid["issues"] == ["unresolved_heading"]:
            earlier = tables[grid["continued_header"]]
            if earlier["entries"] and not earlier["issues"]:
                grid["heading"] = earlier["heading"]
                grid["issues"].clear()
        if grid["issues"]:
            # Raw cells and tentative tuples remain inspectable. No admission by count.
            grid["held_entries"] = grid["entries"]
            grid["entries"] = []
    if timings is not None:
        timings.update(table=projection, index=perf_counter()-started-projection)
    return dict(source=dict(book=book, version=version, export=export_hash),
                pages=dict(pages), items=items, tables=tables)


def load(path, book, version, printed=None):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    doc = json.loads(raw)
    del raw
    return build(doc, book, version, digest, printed)
