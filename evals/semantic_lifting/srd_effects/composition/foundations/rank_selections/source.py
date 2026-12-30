"""Independent physical controls for the pinned edition. No runtime text parsing."""

import re
from collections import defaultdict

from evals.semantic_lifting.srd_effects.composition.foundations.advancement.source import (
    controls,
)
from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.source import (
    titles,
)
from semantic_lifting.reviewed import require


def headers(chars):
    lines = defaultdict(list)
    for page, x, y, font, _, text in chars:
        if font == "Cambria-Italic":
            lines[page, x // 300].append((y, text))
    result = {}
    for size, h in titles(chars):
        if size != 12:
            continue
        text = " ".join(t for y, t in lines[h.page, h.x // 300] if h.y < y <= h.y + 41)
        m = re.match(r"(?:Level (\d) (\w+)|(\w+) Cantrip) \(([^)]*)\)", text)
        require(m and h.label not in result, "spell header")
        result[h.label] = (
            int(m[1] or 0),
            m[2] or m[3],
            sorted(x.strip().lower() for x in m[4].split(",")),
            h.page,
        )
    require(len(result) == 339, "header population")
    return result


def listings(chars):
    # Read down each column. A heading can carry to the next column or page.
    # Match an italic name only with its adjacent school in the same row.
    body = [r for r in chars if 33 <= r[0] <= 82]
    schools = defaultdict(list)
    for p, x, y, font, z, text in body:
        if font == "GillSans" and z == 9.5 and x in (189, 439):
            schools[p, x // 300].append((y, text))
    current = None
    result = {}
    for p, x, y, font, z, t in sorted(
        body, key=lambda r: (r[0], r[1] // 300, r[2], r[1])
    ):
        if font == "GillSans-SemiBold" and z == 10.5:
            m = re.fullmatch(r"(?:Cantrips \()?Level (\d) (\w+) Spells\)?", t)
            if m:
                current = (m[2].lower(), int(m[1]))
        if font != "GillSans-Italic" or x not in (67, 317) or z != 9.5:
            continue
        adjacent = [s for b, s in schools[p, x // 300] if abs(b - y) <= 1]
        if not adjacent:
            continue
        require(current and len(adjacent) == 1, "ambiguous printed list")
        key = current[0], t
        require(key not in result, "duplicate printed row")
        result[key] = (current[1], adjacent[0], p)
    require(len(result) == 875, "list population")
    return result


def read(pdf):
    chars = list(spans(pdf))
    return (
        headers([r for r in chars if 107 <= r[0] <= 175]),
        listings(chars),
        controls(iter(chars)),
    )
