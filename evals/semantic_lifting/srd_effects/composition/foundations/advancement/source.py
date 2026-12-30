"""Independent physical controls for the pinned source. No runtime PDF access."""

from collections import defaultdict
from semantic_lifting.reviewed import require


def headings(cells, y):
    bottom = sorted((x, t) for x, b, z, t in cells if b == y and z == 9.2)
    top = [
        (x, t)
        for x, b, z, t in cells
        if b == y - 11 and z == 9.2 and "Spell Slots per" not in t
    ]
    out = []
    for x, t in bottom:
        prefix = [v for a, v in top if abs(a - x) <= 12]
        require(len(prefix) <= 1, "ambiguous column")
        out.append("Spell Slots Level " + t if t.isdigit() else " ".join(prefix + [t]))
    return out


def physical(cells, y, mode):
    headers = headings(cells, y)
    body = sorted((b, x, t) for x, b, z, t in cells if b > y and z == 9.5)
    ranks = [(b, t) for b, x, t in body if x < 95]
    require([t for b, t in ranks] == list(map(str, range(1, 21))), "rank boundary")
    rows = []
    for rank, (b, t) in enumerate(ranks):
        end = ranks[rank + 1][0] if rank < 19 else b + 28
        fields = [v for top, x, v in body if top == b]
        require(len(fields) == len(headers), f"{mode} {t} width {fields}")
        if mode == "class":
            fx = next(
                x for x, bottom, z, v in cells if bottom == y and v == "Class Features"
            )
            wraps = [v for top, x, v in body if b < top < end and abs(x - fx) <= 2]
            fields[2] = " ".join([fields[2]] + wraps)
        rows.append(fields)
    return dict(columns=headers, rows=rows, header=y)


def controls(spans):
    cells = defaultdict(list)
    jobs = {}
    for p, x, y, f, z, t in spans:
        if 28 <= p <= 82 and z == 18 and f == "GillSans-SemiBold":
            jobs[p] = t.lower()
        if 28 <= p <= 82 or (p in (23, 26) and x < 300):
            cells[p].append((x, y, z, t))
    out = {}
    for page, items in cells.items():
        for x, y, z, t in items:
            if z != 9.2:
                continue
            if page == 23 and t == "Experience Points":
                key, mode = "level_advancement_table", "total"
            elif page == 26 and t == "Level":
                key, mode = "multi_spell_slot_table", "combined"
            elif page >= 28 and t == "Class Features":
                key, mode = jobs[max(i for i in jobs if i <= page)], "class"
            else:
                continue
            require(key not in out, "duplicate source table")
            out[key] = dict(**physical(items, y, mode), page=page, mode=mode)
    require(len(out) == 14, "missing table")
    return out
