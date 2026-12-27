from types import SimpleNamespace
from copy import deepcopy
import pytest
from semantic_lifting.srd_program import Review
from evals.semantic_lifting.srd_effects.composition.occurrences.overlay import apply


def test_preserve_owned_fact_and_reject_conflicts():
    g = SimpleNamespace(
        nodes={
            "a": {"type": "Rule", "mechanics": {"steps": 2}, "semantics": {}},
            "p": {},
        },
        edges=[
            dict(subject="p", predicate="has_rule", object="a"),
            dict(subject="a", predicate="supported_by", object="u"),
        ],
        evidence={"u": {}},
    )
    patch = {
        "a": dict(
            sources=["u"], role="exposure", facts={"limit": 1}, links={"related": "p"}
        )
    }
    for change in (
        dict(sources=["v"]),
        dict(facts={"steps": 3}),
        dict(links={"related": "absent"}),
    ):
        with pytest.raises(Review):
            apply(deepcopy(g), {"a": patch["a"] | change})
    apply(g, patch)
    assert g.nodes["a"]["mechanics"] == {"steps": 2, "limit": 1}
    assert g.edges[-1]["role"] == "related"
    with pytest.raises(Review):
        apply(g, patch)
