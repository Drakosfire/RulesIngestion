"""Synthetic vocabulary. Full SRD comparisons use registered preflight only."""

import pytest

from semantic_lifting.derive import Route
from semantic_lifting.srd_program import Review, Slice


def route(nodes, edges):
    return Route(
        Slice(
            nodes,
            [{"subject": a, "predicate": b, "object": c} for a, b, c in edges]
            + [
                {"subject": k, "predicate": "supported_by", "object": "physical"}
                for k in nodes
            ],
            {"physical": {}},
        ),
        {},
    )


def test_choice_cycle_is_not_a_pool():
    r = route(
        {"A": {}, "B": {}}, [("A", "selection_pool", "B"), ("B", "selection_pool", "A")]
    )
    with pytest.raises(Review, match="cyclic"):
        r.pool("A", None)


def test_multiple_providers_hold():
    r = route(
        {},
        [
            ("source", "ability_provider", "alpha"),
            ("source", "ability_provider", "beta"),
        ],
    )
    with pytest.raises(Review, match="ability_provider"):
        r.single("source", "ability_provider")


def test_dag_orders_forward_dependencies_and_reuses_values():
    r = route({}, [])
    r.outputs = {"sum": ("add", "%x", "%x"), "x": ("copy", 4)}
    assert r.emit() == [["x", "copy", 4], ["sum", "add", "%x", "%x"]]
    r.outputs["x"] = ("add", "%sum", 1)
    with pytest.raises(Review, match="cycle"):
        r.emit()


def test_proof_requires_verified_reference():
    r = route({"a": {"level": 3}}, [])
    r.g.evidence.clear()
    with pytest.raises(Review, match="unsupported"):
        r.ref("a", "level")


def test_tier_is_independent_of_class_rank():
    r = route(
        {
            "grant": {},
            "capacity": {"level": 8, "slot_tier": 2, "units": 4},
            "limit": {
                "usage_input": "spent",
                "mechanics": {
                    "applies_to_slotless_casts": False,
                    "slot_spends_for_casting_per_turn": 1,
                },
            },
            "cost": {
                "stock_input": "remaining",
                "mechanics": {
                    "requires_slot_at_least_spell_level": True,
                    "slots_spent_on_cast": 1,
                },
            },
        },
        [
            ("grant", "payment", "cost"),
            ("cost", "capacity", "capacity"),
            ("cost", "turn_limit", "limit"),
        ],
    )
    r.g.edges[1]["scope"] = "units"
    r.outputs["available"] = r.resources("grant", 3, [])
    assert ["v0", "le", 3, "$capacity.slot_tier"] in r.emit()
    assert "capacity.level" not in r.values
