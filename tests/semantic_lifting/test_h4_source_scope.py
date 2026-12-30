"""Public omission controls for the private source comparison."""

from types import SimpleNamespace
import pytest
from semantic_lifting.reviewed import Review
from evals.semantic_lifting.srd_effects.composition.foundations.source_scope.containment import (
    compare_assignments,
    comparison,
)


def test_cross_page_assignment():
    c = [dict(unit_id="a", pdf_pages=[2, 3])]
    rows = [(2, "a"), (3, "a")]
    assert compare_assignments(["a"], c, rows) == 2
    for broken in [rows[:1], rows + rows[:1], [(2, "a"), (4, "a")]]:
        with pytest.raises(Review):
            compare_assignments(["a"], c, broken)
    with pytest.raises(Review):
        compare_assignments(["a", "a"], c, rows)


def proof():
    edge = dict(subject="a", predicate="uses_concept", object="b", role="pool")
    graph = SimpleNamespace(
        nodes={"a": dict(id="a", mechanics=dict(count=1, other=4)), "b": dict(id="b")},
        edges=[edge.copy(), dict(subject="a", predicate="supported_by", object="ref")],
    )
    report = dict(
        claims=[
            dict(
                node=dict(id="a", mechanics=dict(count=1)),
                support=[dict(evidence_id="ref")],
            )
        ],
        relations=[dict(edge=edge)],
        unanchored_nodes=[dict(node=dict(id="b"))],
        evidence=dict(ref=dict(kind="joined_replay_unit", text="fixture")),
    )
    return report, graph, {"ref": "fixture"}


def test_containment_preserves_qualifiers_and_types():
    report, g, u = proof()
    _, summary, _, delta = comparison(report, g, u)
    assert summary["additive"] == 1 and not summary["changed"] and not delta["edges"]
    g.nodes["a"]["mechanics"]["count"] = True
    g.edges[0]["role"] = "other"
    del g.nodes["b"]
    _, summary, _, delta = comparison(report, g, u)
    assert summary["changed"] == {"a": ["count"]} and delta["missing"] == ["b"]
    assert delta["edges"] == [report["relations"][0]["edge"]]
    with pytest.raises(Review, match="changed"):
        comparison(report, g, {})


@pytest.mark.parametrize("change", ["locator", "different subject", "missing"])
def test_locator_and_redirect_are_not_direct_evidence(change):
    report, g, u = proof()
    if change == "missing":
        g.edges.pop()
    if change == "locator":
        g.edges[1]["predicate"] = "located_by"
    if change == "different subject":
        g.edges[1]["subject"] = "b"
    _, summary, support, delta = comparison(report, g, u)
    assert summary["support"] == {change: 1}
    assert support["a"][0]["disposition"] == change
    assert delta["lost"] == [("a", "ref")]
