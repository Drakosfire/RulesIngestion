import pytest

from semantic_lifting.consequences import consequences
from semantic_lifting.damage import Damage
from semantic_lifting.srd_program import Review, Slice


def resolve(push=None, objects=None, sound=None):
    nodes = {"creature": {}, "rules_object": {}}
    edges = [
        {"subject": k, "predicate": "supported_by", "object": "unit"} for k in nodes
    ]
    for role, key in [("recipient", "creature"), ("object_recipient", "rules_object")]:
        if key == "creature" or objects is not None:
            edges.append(
                {
                    "subject": "owner",
                    "predicate": "uses_concept",
                    "role": role,
                    "object": key,
                }
            )
    motion = push is not None or objects is not None
    return consequences(
        Damage(Slice(nodes, edges, {"unit": {}}), {}),
        "owner",
        {
            "push_on": push,
            "object_requirements": objects,
            "audible_feet": sound,
            "push_direction": "away_from_caster" if motion else None,
        },
        {"push_feet": 20} if motion else {},
    )


def test_independent_triggers():
    assert resolve(push="failure") == [
        {"when": "failure", "kind": "push_away", "feet": 20}
    ]
    assert resolve(sound=120) == [{"when": "cast", "kind": "audible", "feet": 120}]
    assert resolve(objects=["unsecured", "entirely_inside"]) == [
        {"when": "cast", "kind": "push_unsecured_inside_away", "feet": 20}
    ]


@pytest.mark.parametrize(
    "bad",
    [{}, {"objects": ["unsecured"]}, {"push": "damage"}, {"sound": 0}, {"sound": True}],
)
def test_reject_unbound_or_unsupported(bad):
    with pytest.raises(Review):
        resolve(**bad)
