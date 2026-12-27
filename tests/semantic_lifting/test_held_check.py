from evals.semantic_lifting.srd_effects.composition.held.check import partition, amend
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice
import pytest


def test_direction_independent_and_non_owner_reference():
    groups = partition(
        {"A", "B", "C"},
        {"A": {"x"}, "B": {"y"}, "C": {"z"}},
        [
            dict(predicate="uses_concept", subject="y", object="A"),
            dict(predicate="uses_concept", subject="x", object="A"),
            dict(predicate="unrelated", subject="x", object="C"),
        ],
    )
    assert groups == [{"A", "C"}, {"B"}]


def test_wrong_owner_and_preserved_evidence():
    g = Slice(
        {"a": dict(mechanics={"success_divisor": 2}, semantics={})}, [], {"origin": {}}
    )
    patch = {"cast": {"owner": "a", "rounding": "initial_save_rounding_context"}}
    with pytest.raises(Review, match="crosses owners"):
        amend(g, {"cast": {"b"}}, patch)
    new = amend(g, {"cast": {"a"}}, patch)
    assert (
        new.evidence == g.evidence and g.nodes["a"]["semantics"] == {} and not g.edges
    )
    assert new.edges[0]["role"] == new.nodes["a"]["semantics"]["rounding_role"]
