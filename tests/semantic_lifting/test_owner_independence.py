import pytest
from semantic_lifting.compose import verify_owners
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def edge(a, p, b):
    return dict(subject=a, predicate=p, object=b)


def sample():
    return Slice(
        {"a": {}, "b": {}, "x": {"semantics": {}}, "y": {"semantics": {}}},
        [
            edge("a", "has_rule", "x"),
            edge("b", "has_rule", "y"),
            edge("x", "uses_concept", "a"),
            edge("y", "uses_concept", "b"),
            edge("y", "uses_concept", "a"),
        ],
        {},
    )


def test_cross_reference_never_becomes_local_owner():
    g = sample()
    verify_owners(g, "a", ["x"])
    verify_owners(g, "b", ["y"])
    g.edges.reverse()
    verify_owners(g, "a", ["x"])


@pytest.mark.parametrize(
    "remove,add", [(0, None), (1, None), (2, None), (None, "a"), (None, "b")]
)
def test_lost_or_conflicting_owner_fails_closed(remove, add):
    g = sample()
    if remove is not None:
        g.edges.pop(remove)
    if add:
        g.edges.append(edge(add, "has_rule", "y"))
    with pytest.raises(Review):
        verify_owners(g, "a", ["x"])
