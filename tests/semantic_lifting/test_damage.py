import pytest

from semantic_lifting.damage import pool, scaling
from semantic_lifting.srd_program import Review

SLOT = {"effective_level_source": "slot_level", "scope": "this_casting"}
TIERS = {"level_basis": "total_character_level"}


def test_equivalent_encodings():
    assert pool({"base_d12": 3}) == pool({"base_dice": 3, "die_sides": 12}) == (3, 12)
    for key in ("extra_dice_per_slot", "extra_d12_per_slot"):
        assert scaling(2, {"base_slot": 2, key: 3}, SLOT, 3, 12) == {
            "basis": "slot",
            "base": 2,
            "increment": 3,
        }


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {"base_d8": 0},
        {"base_d8": True},
        {"base_d6": 2, "base_d8": 3},
        {"base_dice": 2},
        {"base_d6": 2, "die_sides": 6, "base_dice": 2},
    ],
)
def test_ambiguous_amount(fields):
    with pytest.raises(Review):
        pool(fields)


@pytest.mark.parametrize(
    "fields",
    [
        {"base_slot": 1, "extra_d8_per_slot": 2},
        {"base_slot": 2, "extra_d6_per_slot": 1},
        {"base_slot": 1, "extra_d6_per_slot": 1, "extra_dice_per_slot": 1},
    ],
)
def test_invalid_progression(fields):
    with pytest.raises(Review):
        scaling(1, fields, SLOT, 1, 6)


def test_tier_numeric_order_and_ownership():
    data = {"dice_at_minimum_character_level": {"11": 3, "1": 1, "5": 2}}
    assert scaling(0, data, TIERS, 1, 6)["tiers"] == [(1, 1), (5, 2), (11, 3)]
    with pytest.raises(Review):
        scaling(0, data, SLOT, 1, 6)
    with pytest.raises(Review):
        scaling(0, data, TIERS, 2, 6)


@pytest.mark.parametrize("sibling", [True, False])
def test_ignition_requires_supported_owner_and_literal_permission(sibling):
    from semantic_lifting.damage import Damage
    from semantic_lifting.srd_program import Slice

    owner = "extra" if sibling else "effect"
    nodes = {
        "root": {"kind": "Spell"},
        "effect": {
            "recipients": "simultaneous",
            "area_consequence": True,
            "mechanics": {},
        },
        "scale": {},
        "glossary_burning": {},
    }
    nodes.setdefault(owner, {})
    edges = [
        {"subject": k, "predicate": "supported_by", "object": "source"} for k in nodes
    ]
    for key in {"effect", "scale", owner}:
        edges.append({"subject": "root", "predicate": "has_rule", "object": key})
    edges.extend(
        [
            {"subject": "root", "predicate": "deals_damage", "object": "effect"},
            {"subject": "root", "predicate": "scales_damage_by", "object": "scale"},
            {
                "subject": owner,
                "predicate": "uses_concept",
                "object": "glossary_burning",
                "role": "object_condition",
            },
        ]
    )
    graph = Slice(nodes, edges, {"source": {}})
    with pytest.raises(
        Review, match="unsupported ownership" if sibling else "unbound area"
    ):
        Damage(graph, {}).lower("root")
    edges.append(
        {
            "subject": "root",
            "predicate": "uses_concept",
            "object": owner,
            "role": "area_consequence",
        }
    )
    for value in [False, 1, "true"]:
        nodes[owner]["ignites_flammable_not_worn_or_carried"] = value
        with pytest.raises(Review, match="unsupported object"):
            Damage(graph, {}).lower("root")


def test_fixed_damage_requires_explicit_policy_and_unambiguous_slot_terms():
    assert scaling(7, {}, SLOT, 7, 10, fixed=True) == {"basis": "fixed", "base": 7}
    with pytest.raises(Review):
        scaling(7, {}, SLOT, 7, 10)
    for conflict in (
        {"base_slot": 7},
        {"extra_d10_per_slot": 1},
        {"dice_at_minimum_character_level": {}},
    ):
        with pytest.raises(Review):
            scaling(7, conflict, SLOT, 7, 10, fixed=True)
