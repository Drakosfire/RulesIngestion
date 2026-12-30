"""Independent audit of the pinned SRD's visible structure. Never an action loader."""

from collections import Counter, defaultdict
from dataclasses import dataclass

from semantic_lifting.reviewed import require


@dataclass(frozen=True, order=True)
class Title:
    page: int
    x: int
    y: int
    label: str


def titles(spans):
    """Reassemble split spans, wrapped labels and small capitals on this edition."""
    parts = defaultdict(list)
    for p, x, y, font, size, text in spans:
        if font == "GillSans-SemiBold-SC700" and size in (8.4, 12):
            parts[p, x // 300, y - (3 if size == 8.4 else 0), 12].append(
                (x, (" " if size == 12 else "") + text)
            )
        elif font == "GillSans-SemiBold" and size >= 12:
            parts[p, x // 300, y, size].append((x, " " + text))
    out = []
    for (page, col, y, size), pieces in sorted(parts.items()):
        x = min(pieces)[0]
        name = "".join(t for _, t in sorted(pieces)).strip()
        if out:
            length, t = out[-1]
            if (t.page, t.x, length) == (page, x, size) and 0 < y - t.y <= size + 2:
                out[-1] = (size, Title(page, x, t.y, t.label + " " + name))
                continue
        out.append((size, Title(page, x, y, name)))
    return out


def level_rows(spans, classes):
    result = {}
    for p, x, y, font, z, name in spans:
        if name != "Class Features" or z != 9.2 or p < 28:
            continue
        actor = max(t for t in classes if t.page <= p).label
        cells = [
            (a, b, t) for pg, a, b, f, h, t in spans if pg == p and h == 9.5 and b > y
        ]
        starts = sorted((b, t) for a, b, t in cells if a < x - 55)
        require(
            [t for _, t in starts] == list(map(str, range(1, 21))),
            "missing advancement row",
        )
        require(actor not in result, "duplicate progression")
        records = []
        for i, (top, rank) in enumerate(starts):
            bottom = starts[i + 1][0] if i < 19 else top + 28
            pb = [t for a, b, t in cells if x - 55 <= a < x - 10 and b == top]
            features = [t for a, b, t in cells if abs(a - x) <= 2 and top <= b < bottom]
            require(len(pb) == 1 and features, "unreadable progression cell")
            records.append((rank, pb[0], " ".join(features)))
        result[actor] = records
    require(len(result) == len(classes), "missing progression table")
    return result


def inventory(spans, toc):
    heads = titles(spans)
    by = defaultdict(list)
    section = None
    for size, h in heads:
        if size == 14:
            section = h
        p = h.page
        if size == 14.8:
            by["monster" if p >= 258 else "embedded creature"].append(h)
        elif size == 18 and 28 <= p <= 82:
            by["class"].append(h)
        elif size == 14 and 28 <= p <= 82 and " Subclass:" in h.label:
            by["subclass"].append(h)
        elif size == 12:
            if 107 <= p <= 175:
                by["spell"].append(h)
            if 209 <= p <= 253:
                by["magic item"].append(h)
            if 87 <= p <= 88:
                by["feat"].append(h)
            if 93 <= p <= 94 and (p < 94 or h.x < 300 or h.y < 235):
                by["tool"].append(h)
            if 83 <= p <= 86:
                require(section is not None, "missing origin heading")
                if section.label in ("Background Descriptions", "Species Descriptions"):
                    by[section.label.split()[0].lower()].append(h)
    parent = None
    for p, x, y, font, z, t in spans:
        if z != 9.5:
            continue
        if p == 91 and x == 61:
            by["weapon"].append(Title(p, x, y, t))
        if p == 92 and x in (75, 76):
            by["armor"].append(Title(p, x, y, t))
        if p == 95 and x in (67, 320):
            suffix = [
                s
                for pg, a, b, _, sz, s in spans
                if pg == p
                and b == y
                and x < a < x + 120
                and sz == 9.5
                and s.startswith("(")
            ]
            by["gear"].append(Title(p, x, y, " ".join([t] + suffix)))
        if p == 96 and x == 67:
            by["ammunition" if y < 200 else "arcane focus"].append(Title(p, x, y, t))
        if p == 97 and x in (67, 317):
            by["druidic focus" if x == 67 else "holy focus"].append(Title(p, x, y, t))
        if p == 100 and x in (317, 325):
            if x == 325:
                require(parent and y > parent.y, "unattached tack option")
                t = parent.label + ", " + t
            elif y == 412:
                parent = Title(p, x, y, t)
                continue
            by["mount" if y < 320 else "tack"].append(Title(p, x, y, t))
        if p == 101 and x == 67:
            by["vehicle"].append(Title(p, x, y, t))
    check_blocks(by["monster"] + by["embedded creature"], spans)
    for family, items in by.items():
        require(len(items) == len({t.label for t in items}), "duplicate " + family)
    for family in ("class", "subclass", "background", "species"):
        require(
            {t.label for t in by[family]} <= {h for _, h, _ in toc}, "outline " + family
        )
    require(
        {k: len(v) for k, v in by.items()}
        == {
            "ammunition": 5,
            "arcane focus": 5,
            "armor": 13,
            "background": 4,
            "class": 12,
            "druidic focus": 3,
            "embedded creature": 6,
            "feat": 17,
            "gear": 82,
            "holy focus": 3,
            "magic item": 258,
            "monster": 330,
            "mount": 8,
            "species": 9,
            "spell": 339,
            "subclass": 12,
            "tack": 10,
            "tool": 25,
            "vehicle": 7,
            "weapon": 38,
        },
        "edition coverage changed",
    )
    return by, level_rows(spans, by["class"])


def check_blocks(blocks, spans):
    # Count and pair a separate printed field in the same page column.
    ac = Counter(
        (p, x // 300) for p, x, y, f, z, s in spans if f == "Optima-Bold" and s == "AC"
    )
    require(ac == Counter((h.page, h.x // 300) for h in blocks), "stat block coverage")
