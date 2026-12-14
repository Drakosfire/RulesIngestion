"""Recover inspectable row candidates from the printed structure of sibling tables.

No change to admitted grid entries, owner, scope or paragraph boundaries.
"""
from collections import defaultdict
from itertools import islice
import re

from extraction.native_source import HEADINGS, usable, overlaps


def family(title):
    match = re.fullmatch(r"([^0-9]*)([0-9]+)([^0-9]*)", title)
    if match and (match[1].strip() or match[3].strip()):
        return (match[1], match[3]), int(match[2])
    return None, None


def fragments(items, keys):
    """Group adjacent text spans at the same native baseline without rewriting text."""
    rows = []
    for key in keys:
        item = items[key]
        if item["kind"] != "text" or not usable(item) or not item["box"]:
            break
        box = item["box"]
        if not rows or abs(items[rows[-1][0]]["box"]["t"] - box["t"]) > 1:
            rows.append([])
        rows[-1].append(key)
    return rows


def fields(items, row, header, domains):
    n = len(header)
    if not 2 <= len(row) <= n:
        return None
    spans = []
    for i, key in enumerate(row):
        box = items[key]["box"]
        if (i and box["l"] <= items[row[i-1]]["box"]["l"]
                or box["coord_origin"] != items[header[i]]["box"]["coord_origin"]):
            return None
        # Reject misplaced columns instead of shifting surviving values left.
        distances = [abs(items[h]["box"]["l"] - box["l"]) for h in header]
        axis = [items[h]["box"]["l"] for h in header]
        if any(a >= b for a, b in zip(axis, axis[1:])):
            return None
        if (box["l"] < axis[0] - (axis[1]-axis[0])/2
                or box["l"] > axis[-1] + (axis[-1]-axis[-2])/2):
            return None
        if distances.index(min(distances)) != i or distances.count(min(distances)) > 1:
            return None
        spans.append((key, 0, len(items[key]["text"])))
    if len(spans) == n:
        return spans
    if len(spans) != n-1:
        return None
    # Only split a fused final pair when exactly one source-attested split exists.
    key, _, _ = spans.pop()
    text = items[key]["text"]
    splits = []
    for space in re.finditer(r"\s+", text):
        a, b = text[:space.start()], text[space.end():]
        if a in domains[-2] and b in domains[-1]:
            splits.append([(key, 0, space.start()), (key, space.end(), len(text))])
    return spans + splits[0] if len(splits) == 1 else None


def candidates(index):
    items, tables, pages = index["items"], index["tables"], index["pages"]
    patterns = defaultdict(list)
    result = {}
    for key, g in tables.items():
        if not g.get("signature") or not g["entries"] or g.get("borrowed"):
            continue
        name, _ = family(items[g["heading"]]["text"])
        labels = tuple(g["signature"])
        if name and len(set(labels)) == len(labels):
            patterns[name, labels].append(key)

    for page, keys in pages.items():
        for pos, h in enumerate(keys):
            heading = items[h]
            if heading["kind"] not in HEADINGS or not usable(heading):
                continue
            name, _ = family(heading["text"])
            if not name:
                continue
            rows = fragments(items, islice(keys, pos+1, None))
            if not rows:
                continue
            header = rows[0]
            labels = tuple(items[k]["text"] for k in header)
            samples = patterns.get((name, labels))
            if (not samples or len(labels) < 2 or not overlaps(heading, items[header[0]])
                    or any(items[h]["container"] != heading["container"] for h in header)):

                continue
            domains = [set() for _ in labels]
            for sample in samples:
                grid = tables[sample]
                for entry in grid["entries"]:
                    for j, i in enumerate(entry["cells"]):
                        domains[j].add(grid["cells"][i]["text"])
            found, held = [], []
            for row in rows[1:]:
                cells = fields(items, row, header, domains)
                if cells and all(items[k]["container"] == heading["container"] for k in header+row):
                    found.append(cells)
                else:
                    held.append(row)
            result[h] = dict(heading=h, header=header, rows=found, held=held, samples=samples)

        for pos, key in enumerate(keys):
            if key not in tables or tables[key]["entries"]:
                continue
            g = tables[key]
            signature = tuple(g.get("signature", []))
            if not signature:
                continue
            if pos == 0 and pages.get(page-1):
                left = pages[page-1][-1]
                prev = tables.get(left)
                if (not prev or not prev["entries"] or tuple(prev.get("signature", ())) != signature
                        or items[left]["container"] != items[key]["container"]):
                    continue
                h = prev["heading"]
                name, number = family(items[h]["text"])
                if not name or len(keys) < 2 or items[keys[1]]["kind"] not in HEADINGS:
                    continue
                if (not usable(items[keys[1]]) or items[keys[1]]["container"] != items[key]["container"]
                        or family(items[keys[1]]["text"]) != (name, number+1)):
                    continue
            elif pos:
                prev_key = keys[pos-1]
                h = g["heading"] or items[key]["parent"]
                if not h and items[key]["path"]:
                    last = items[key]["path"][-1]
                    matches = result.get(last, {})
                    if matches.get("rows") and matches["rows"][-1][-1][0] == prev_key:
                        h = last
                if not h:
                    continue
                if prev_key != h and (not result.get(h, {}).get("rows")
                                      or result[h]["rows"][-1][-1][0] != prev_key):
                    continue
                name, _ = family(items[h]["text"])
            else:
                continue
            if name and (name, signature) in patterns and items[h]["container"] == items[key]["container"]:
                if g["issues"] not in (["unverified_header"], ["unresolved_heading"]):
                    continue
                cells = g["cells"]
                ordered = sorted(range(len(cells)), key=lambda i: (
                    cells[i]["start_row_offset_idx"], cells[i]["start_col_offset_idx"]))
                width = len(signature)
                if (g["holes"] or len(ordered) <= width or len(ordered) % width or any(
                        (cells[i]["start_row_offset_idx"], cells[i]["start_col_offset_idx"])
                        != divmod(n, width) or not cells[i]["text"].strip()
                        for n, i in enumerate(ordered))):
                    continue
                result[key] = dict(heading=h, samples=patterns[name, signature],
                                   native_rows=[ordered[i:i+width] for i in range(width, len(ordered), width)],
                                   reason="check_printed_heading_and_columns")
    return result
