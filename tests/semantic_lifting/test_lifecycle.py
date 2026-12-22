import pytest

from semantic_lifting.lifecycle import Effects
from semantic_lifting.srd_program import Review, Slice


def graph():
    nodes = {
        "link": {},
        "entry": {
            "mechanics": {"applies_conditions": ["Y"], "y_persists": True},
            "inherited_lifetimes": {"y": "independent"},
        },
    }
    edges = [{"subject": k, "predicate": "supported_by", "object": "u"} for k in nodes]
    edges.extend(
        [
            {"subject": "link", "predicate": "lifetime_evidence", "object": "entry"},
            {
                "subject": "link",
                "predicate": "uses_concept",
                "object": "x",
                "role": "condition",
            },
            {
                "subject": "link",
                "predicate": "uses_concept",
                "object": "y",
                "role": "entailed_condition",
            },
            {"subject": "x", "predicate": "has_rule", "object": "entry"},
            {"subject": "entry", "predicate": "uses_concept", "object": "link"},
        ]
    )
    return Slice(nodes, edges, {"u": {}})


def test_retention_needs_matching_evidence():
    g = graph()
    assert Effects(g, {}).implications()["x"]["grants"] == {"y": "independent"}
    g.nodes["entry"]["mechanics"]["y_persists"] = False
    with pytest.raises(Review, match="retention"):
        Effects(g, {}).implications()


def test_reject_entailment_cycle():
    g = graph()
    g.edges[4]["object"] = "x"
    g.nodes["entry"] = {
        "mechanics": {"applies_conditions": ["X"]},
        "inherited_lifetimes": {"x": "source"},
    }
    with pytest.raises(Review, match="cycle"):
        Effects(g, {}).implications()
