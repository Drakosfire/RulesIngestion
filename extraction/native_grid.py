"""Address Docling cells directly. Materialize only unambiguous row tuples."""
from collections import defaultdict
import re


def bounds(cell):
    return tuple(cell[f"{edge}_{axis}_offset_idx"]
                 for axis in ("row", "col") for edge in ("start", "end"))


def members(text):
    """Literal slices for a potential list. A comma alone establishes no semantics."""
    return [(m.start(), m.end()) for m in re.finditer("[^,]+", text)]


def project(item, previous=None):
    """Return all cells even on abstention. previous must share a verified scope."""
    data = item["data"]
    cells = data["table_cells"]
    result = dict(cells=cells, entries=[], issues=[], holes=[], headers=[], groups=[])
    issues = result["issues"]
    height, width = data["num_rows"], data["num_cols"]
    if type(height) != int or type(width) != int or min(height, width) < 1:
        issues.append("invalid_dimensions")
        return result
    lookup = {}
    rows = defaultdict(set)
    for i, cell in enumerate(cells):
        r, end, c, right = bounds(cell)
        if (not all(type(n) == int for n in (r, end, c, right))
                or not (0 <= r < end <= height and 0 <= c < right <= width)
                or cell.get("row_span", end-r) != end-r or cell.get("col_span", right-c) != right-c):
            issues.append("invalid_span")
            return result
        for y in range(r, end):
            rows[y].add(i)
            for x in range(c, right):
                if (y, x) in lookup:
                    issues.append("overlap")
                    return result
                lookup[y, x] = i
    result["holes"] = [(y, x) for y in range(height) for x in range(width)
                       if (y, x) not in lookup]
    # A sparse top band can have blank slots above or below a verified column label.
    depth = 0
    while depth < height and rows[depth] and all(
            cells[i].get("column_header") for i in rows[depth]):
        depth += 1
    first = [cells[lookup[0, x]]["text"] if (0, x) in lookup else None
             for x in range(width)]
    independent = all(bounds(cells[i])[1] == 1 and bounds(cells[i])[3]-bounds(cells[i])[2] == 1
                      for i in rows[0])
    if depth <= 1 and independent and all(s and s.strip() for s in first):
        result["signature"] = first
    repeated = (previous and previous.get("signature") and
                previous["signature"] == result.get("signature"))
    if not depth and repeated:
        result["borrowed"] = previous["source"]
        depth = 1
    if not depth or depth == height:
        issues.append("unverified_header")
        return result
    for x in range(width):
        column = list(dict.fromkeys(lookup[y, x] for y in range(depth) if (y, x) in lookup))
        if not column or any(not cells[i]["text"].strip() for i in column):
            issues.append("missing_column_header")
            return result
        result["headers"].append(column)
    labels = [tuple(cells[i]["text"] for i in col) for col in result["headers"]]
    # Repeated horizontal groups have independent row keys.
    period = next(n for n in range(1, width+1)
                  if width % n == 0 and labels[:n] * (width // n) == labels)
    if period == 1 and width > 1:
        issues.append("indistinguishable_columns")
        return result
    group = None
    for y in range(depth, height):
        if any(cells[i].get("row_section") for i in rows[y]):
            if len(rows[y]) != 1 or not all((y, x) in lookup for x in range(width)):
                issues.append("ambiguous_group")
                result["entries"].clear()
                return result
            group, = rows[y]
            result["groups"].append(group)
            continue
        for start in range(0, width, period):
            ids = [lookup.get((y, x)) for x in range(start, start+period)]
            if any(i is None or not cells[i]["text"].strip() for i in ids):
                issues.append(["incomplete", y, start])
                continue
            if any(cells[i].get("column_header") or bounds(cells[i])[3]-bounds(cells[i])[2] != 1
                   for i in ids):
                issues.append(["ambiguous_body", y, start])
                continue
            result["entries"].append(dict(row=y, column=start, cells=ids, group=group))
    return result
