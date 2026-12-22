"""Unrelated identities and values test the generic relationship traversal."""

import pytest

from semantic_lifting.mitigation import compile_policy
from semantic_lifting.srd_program import Review, Slice


def graph():
    values = {
        "source": {},
        "effect": {},
        "pool": {"minimum_damage": 0},
        "sequence": {"stages": ["adjustments", "resistance", "vulnerability"]},
        "r": {"rounding": "down", "divisor": 3},
        "v": {"multiplier": 4},
        "i": {"damage_taken": 0},
        "limit": {"max_each_category_per_damage_type": 1},
        "hp": {"change": "subtract"},
        "bounds": {"lower": 0, "upper": "maximum_hp"},
        "spill": {"damage_basis": "remainder_after_drop"},
        "buffer": {
            "damage_order": ["temporary_hit_points", "actual_hit_points"],
            "adjudication_at_zero": {
                "fully_absorbed_damage_trigger": ["yes", "no"],
                "lethal_threshold_damage_basis": ["before", "after"],
            },
        },
    }
    edges = [
        {"subject": key, "predicate": "supported_by", "object": "unit"}
        for key in values
    ]
    for predicate in ("has_rule", "deals_damage"):
        edges.append({"subject": "source", "predicate": predicate, "object": "effect"})
    for node, roles in [
        ("effect", {"amount": "pool"}),
        ("pool", {"mitigation": "sequence"}),
        (
            "sequence",
            {
                "resistance": "r",
                "vulnerability": "v",
                "immunity": "i",
                "allocation": "hp",
                "stacking": "limit",
            },
        ),
        (
            "hp",
            {
                "bounds": "bounds",
                "damage_allocation_context": "buffer",
                "remainder": "spill",
            },
        ),
    ]:
        for role, obj in roles.items():
            edges.append(
                {
                    "subject": node,
                    "predicate": "uses_concept",
                    "object": obj,
                    "role": role,
                }
            )
    return Slice({k: {"mechanics": v} for k, v in values.items()}, edges, {"unit": {}})


def compile_test(g):
    return compile_policy(
        g, {"revision": 1, "ruleset": "synthetic", "review": {}}, ["source"], "test"
    )["decision"]["routes"][0]["steps"][0]


def test_derived_factors():
    step = compile_test(graph())
    assert (step["divisor"], step["multiplier"]) == (3, 4)


@pytest.mark.parametrize(
    ("owner", "field", "value"),
    [
        ("sequence", "stages", ["adjustments", "resistance", "resistance"]),
        ("limit", "max_each_category_per_damage_type", 0),
        ("r", "rounding", "up"),
        ("i", "damage_taken", 1),
        ("buffer", "damage_order", ["actual_hit_points"]),
        ("buffer", "adjudication_at_zero", {}),
    ],
)
def test_conflicts(owner, field, value):
    g = graph()
    g.nodes[owner]["mechanics"][field] = value
    with pytest.raises(Review):
        compile_test(g)
