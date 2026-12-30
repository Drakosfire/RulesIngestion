from copy import deepcopy

import pytest

from semantic_lifting.common_terms import spell_view
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def annotated():
    heading = dict(family="spell", page=2, x=4, y=6, title="Test", source="b" * 64)
    nodes = {
        "entry": dict(
            kind="Spell",
            classes=["a"],
            level=1,
            definition_witness=heading,
            mechanics={"x": 3},
        ),
        "list": dict(list_tier=1),
        "a": {},
    }
    edges = [
        dict(subject="entry", predicate="candidate_from", object="list"),
        dict(
            subject="entry",
            predicate="uses_concept",
            role="spell_list_membership_preparation_not_asserted",
            object="list",
        ),
        dict(subject="list", predicate="class_list_for", object="a"),
        dict(subject="entry", predicate="supported_by", object="text"),
        dict(subject="entry", predicate="uses_concept", role="effect", object="list"),
    ]
    return Slice(nodes, edges, {"text": {}})


def test_views_preserve_foreign_claims_and_unknown_terms():
    graph = annotated()
    graph.nodes["entry"]["unrecognized"] = True
    original = deepcopy(graph)
    view = spell_view(graph)
    assert graph == original
    assert view.nodes["entry"] == dict(
        kind="Spell", classes=["a"], level=1, mechanics={"x": 3}, unrecognized=True
    )
    assert view.edges == original.edges[2:]
    assert view.evidence == original.evidence


@pytest.mark.parametrize(
    "change",
    [
        lambda g: g.edges.pop(1),
        lambda g: g.edges[2].update(object="other"),
        lambda g: g.nodes["list"].update(list_tier=True),
        lambda g: g.nodes["entry"]["definition_witness"].update(mechanics={"y": 4}),
        lambda g: g.edges[0].update(role="damage"),
        lambda g: g.edges[1].update(cost=1),
        lambda g: g.edges.append(g.edges[0]),
        lambda g: g.edges.append(g.edges[1]),
    ],
)
def test_refuse_inconsistent_or_overloaded_metadata(change):
    g = annotated()
    change(g)
    with pytest.raises(Review):
        spell_view(g)
