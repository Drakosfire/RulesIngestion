"""Advancement proof controls with synthetic values and no private source."""

from copy import deepcopy
from types import SimpleNamespace
import pytest
from semantic_lifting.reviewed import Review
from evals.semantic_lifting.srd_effects.composition.foundations.advancement import (
    source as s,
    tables as t,
)


def sample():
    columns = ["Rank", "Reputation", "Orders"]
    values = [["1", "0", "—"], ["2", "2", "Scout"]]
    src = dict(mode="class", columns=columns, page=1, header=30, rows=values)
    node = dict(columns=columns.copy(), rows=[["1", "0", "-"], ["2", "2", "Scout"]])
    return node, src


def test_unavailable_and_zero_are_distinct():
    node, src = sample()
    node["progression_witness"] = t.qualify(node, src, "edition")
    graph = SimpleNamespace(nodes={"test": node})
    rows = t.table(graph, "test")
    assert rows[1] == dict(Rank="1", Reputation="0", Orders=None)
    assert rows[2]["Orders"] == "Scout"
    node["rows"][1][1] = "1"
    with pytest.raises(Review, match="row drift"):
        t.table(graph, "test")


def test_independent_printed_cells_and_shape():
    node, src = sample()
    for change in [
        "duplicate",
        "missing",
        "swapped",
        "substitution",
        "marker",
        "level",
    ]:
        item = deepcopy(node)
        if change == "duplicate":
            item["columns"][1] = "Rank"
        if change == "missing":
            item["rows"].pop()
        if change == "swapped":
            item["columns"].reverse()
        if change == "substitution":
            item["rows"][1][1] = "6"
        if change == "marker":
            item["rows"][0][2] = "0"
        if change == "level":
            item["rows"][1][0] = "1"
        with pytest.raises(Review):
            t.qualify(item, src, "edition")


def test_vector_absences_and_type_confusion():
    columns = ["Level"] + [f"Spell Slots Level {i}" for i in range(1, 10)]
    src = dict(
        mode="combined",
        page=2,
        header=7,
        rows=[["1", "0", "2"] + ["—"] * 7],
        columns=columns,
    )
    node = dict(rows=[dict(level=1, slots=[0, 2] + [0] * 7)])
    meta = t.qualify(node, src, "edition")
    row = t.grid(node, meta)[1]
    assert list(row.values()) == [1, 0, 2] + [None] * 7
    for bad in [True, 0.0, "0", 1]:
        node["rows"][0]["slots"][3] = bad
        with pytest.raises(Review):
            t.qualify(node, src, "edition")


def test_headers_and_wrapped_text():
    cells = [
        (73, 20, 9.2, "Level"),
        (110, 9, 9.2, "Proficiency"),
        (117, 20, 9.2, "Bonus"),
        (153, 20, 9.2, "Class Features"),
        (300, 20, 9.2, "1"),
    ]
    for i in range(1, 21):
        cells.extend(
            (x, 20 + 20 * i, 9.5, value)
            for x, value in [(77, str(i)), (113, "+3"), (153, "New"), (300, "—")]
        )
    cells.append((154, 52, 9.5, "feature"))
    result = s.physical(cells, 20, "class")
    assert result["columns"] == [
        "Level",
        "Proficiency Bonus",
        "Class Features",
        "Spell Slots Level 1",
    ]
    assert result["rows"][0][2] == "New feature"
    with pytest.raises(Review, match="rank boundary"):
        s.physical(cells + [(77, 42, 9.5, "1")], 20, "class")
