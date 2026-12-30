"""Printed controls from each core table, independent of the overview bindings."""

from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)
from semantic_lifting.reviewed import require


def printed(book):
    cells = {}
    titles = {}
    labels = {}
    for p, x, y, f, z, t in spans(book):
        if p > 82:
            break
        if p == 24 and x == 313 and y in (538, 550):
            cells[p, y] = t
        if p < 28:
            continue
        if z == 18 and f == "GillSans-SemiBold":
            require(p not in titles, "duplicate class")
            titles[p] = t
        if z == 9.2 and t == "Primary Ability":
            require(p not in labels, "duplicate requirement")
            labels[p] = (x + 97, y)
        if z == 9.5 and x in (164, 414) and y < 120:
            require((p, x, y) not in cells, "overwritten cell")
            cells[p, x, y] = t
    require(
        cells[24, 538].startswith("at least 13 in")
        and "new class" in cells[24, 538]
        and cells[24, 550].startswith("and your current classes."),
        "threshold",
    )
    require(len(labels) == 12 and labels.keys() == titles.keys(), "missing controls")
    result = {}
    for p, (x, y) in labels.items():
        (cell,) = [cells[p, x, b] for b in range(y - 1, y + 2) if (p, x, b) in cells]
        result[titles[p]] = cell
    require(len(result) == 12, "duplicate title")
    return result
