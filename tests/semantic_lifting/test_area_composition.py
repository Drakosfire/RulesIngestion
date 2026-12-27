"""Small synthetic graphs exercise composition independently of the spell corpus."""

import pytest
from semantic_lifting.areas import assemble
from semantic_lifting.damage import Damage
from semantic_lifting.srd_program import Slice, Review


def build(shape, *more):
    nodes = {"source": {}, "damage_roll": {}}
    edges = []
    for i, (role, fields) in enumerate([("boundary", shape), *more]):
        owner = f"rule{i}"
        nodes[owner] = dict(
            type="Rule",
            mechanics=fields,
            semantics=dict(
                recipient="area", occurrence=role, area_fields=sorted(fields)
            ),
        )
        edges.extend(
            [
                dict(subject="source", predicate="has_rule", object=owner),
                dict(subject=owner, predicate="uses_concept", object="source"),
                dict(subject=owner, predicate="supported_by", object="page"),
            ]
        )
        if role == "exposure":
            edges.append(
                dict(
                    subject=owner,
                    predicate="uses_concept",
                    role="amount",
                    object="damage_roll",
                )
            )
    edges.append(dict(subject="damage_roll", predicate="supported_by", object="page"))
    return assemble(Damage(Slice(nodes, edges, {"page": {}}), {}), "source", 3, 60)


SCREEN = ("continuous", {"blocks_sight": True})
HIT = (
    "exposure",
    dict(
        fixed_damage=True,
        automatic=True,
        base_dice=2,
        die_sides=6,
        damage_type="Cold",
        events=["enters"],
        frequency="per_event",
    ),
)
SPHERE = dict(
    shape="sphere", base_radius_feet=10, base_slot=3, extra_radius_per_slot_feet=5
)


@pytest.mark.parametrize(
    "shape",
    [
        SPHERE,
        dict(shape="square", side_feet=15),
        dict(shape="cylinder", radius_feet=5, height_feet=20),
    ],
)
def test_components_do_not_require_one_another(shape):
    passive = build(shape, SCREEN)
    impact = build(shape, HIT)
    joined = build(shape, SCREEN, HIT)
    assert joined == build(shape, HIT, SCREEN)
    assert "subscriptions" not in passive and not impact["passive"]
    assert joined == {**impact, "passive": passive["passive"]}
    (step,) = joined["subscriptions"].values()
    assert step["pool"]["growth"] == dict(basis="fixed", base=3)
    assert ("extra" in joined["shape"]) == ("extra_radius_per_slot_feet" in shape)


@pytest.mark.parametrize(
    "clauses",
    [
        (),
        (SCREEN, SCREEN),
        (HIT, HIT),
        (("boundary", SPHERE), SCREEN),
        (("continuous", dict(blocks_sight=True, extra=True)),),
        (("continuous", dict(obscurement="Lightly Obscured")),),
        (("exposure", HIT[1] | {"base_slot": 3, "extra_dice_per_slot": 1}),),
        (("exposure", HIT[1] | {"maximum_saves_per_turn": 1}),),
        (("exposure", HIT[1] | {"events": ["enters", "first_entry"]}),),
    ],
)
def test_incomplete_or_ambiguous_components_hold(clauses):
    with pytest.raises(Review):
        build(SPHERE, *clauses)
