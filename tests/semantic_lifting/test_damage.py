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
