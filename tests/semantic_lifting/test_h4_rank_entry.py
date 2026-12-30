"""The compiler follows witnessed identifiers even when none are English."""

import pytest

from semantic_lifting.rank_entry import compile_entry
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def mini():
    nodes = {
        "progress": {"rank_policy": {"entry": "all_held_and_new"}},
        "gate": {
            "entry_binding": {
                "operators": {"&": "all", "|": "any"},
                "threshold": "floor",
                "scope": "new_and_current_classes",
                "table": "overview",
                "refs": ["alpha", "beta"],
            },
            "mechanics": {"floor": 7, "scope": "new_and_current_classes"},
        },
        "overview": {
            "rows": [["Source", "", "A | B", ""]],
            "row_source_unit_ids": ["alpha"],
        },
        "x": {"definition_witness": {"title": "Source", "page": 2}},
        "y": {},
        "z": {"rows": [["Criterion", "A | B"]]},
        "attr1": {"type": "Concept", "ability_label": "A"},
        "attr2": {"type": "Concept", "ability_label": "B"},
    }
    graph = Slice(nodes, [], {"alpha": {"pdf_page": 2}, "beta": {"pdf_page": 3}})

    def add(s, p, o, **kw):
        graph.edges.append(dict(subject=s, predicate=p, object=o, **kw))

    add("gate", "supported_by", "alpha")
    add("gate", "supported_by", "beta")
    add("progress", "entry_policy", "gate")
    add("gate", "uses_concept", "overview", role="primary_ability_reference")
    add("overview", "supported_by", "alpha")
    add("x", "entry_source", "y")
    add("y", "entry_requires", "gate", owner="x")
    add("x", "entry_traits", "z", row=0, heading="Criterion", mode="any")
    add("z", "supported_by", "alpha")
    add("z", "entry_score", "attr1", position=0, label="A")
    add("z", "entry_score", "attr2", position=1, label="B")
    return graph


def read(graph):
    return compile_entry(graph, "progress", {"x"}, graph.nodes.__getitem__)


def test_opaque_ids_and_changed_threshold():
    g = mini()
    expected = {
        "minimum": 7,
        "scope": "all_held_and_new",
        "clauses": {"x": {"fields": ["attr1", "attr2"], "mode": "any"}},
    }
    assert read(g) == expected
    g.edges.reverse()
    assert read(g) == expected


@pytest.mark.parametrize(
    "change",
    ["root", "terms", "join", "owner", "threshold", "evidence", "attribute", "role"],
)
def test_partial_criteria_cannot_fall_back_to_coordinates(change):
    g = mini()
    if change == "root":
        del g.nodes["progress"]["rank_policy"]["entry"]
    if change == "terms":
        g.nodes["z"]["rows"][0][1] = "B"
    if change == "join":
        next(e for e in g.edges if e["predicate"] == "entry_traits")["mode"] = "all"
    if change == "owner":
        next(e for e in g.edges if e["predicate"] == "entry_requires")["owner"] = (
            "other"
        )
    if change == "threshold":
        g.nodes["gate"]["mechanics"]["floor"] = True
    if change == "evidence":
        g.edges.pop(1)
    if change == "attribute":
        del g.nodes["attr1"]["ability_label"]
    if change == "role":
        g.edges.pop()
    with pytest.raises(Review):
        read(g)
