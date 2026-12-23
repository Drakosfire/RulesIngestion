import pytest

from semantic_lifting.restoration import dice
from semantic_lifting.srd_program import Review

POLICY = {"effective_level_source": "slot_level", "scope": "this_casting"}


def test_recovery_uses_slot_terms_without_assuming_die_or_base():
    assert (
        dice(
            {"base_d10": 1, "additional_d10_per_slot": 3},
            {"minimum_slot": 2},
            2,
            POLICY,
        )
        == dice(
            {"base_slot": 2, "base_dice": 1, "die_sides": 10, "extra_dice_per_slot": 3},
            {},
            2,
            POLICY,
        )
        == {
            "base": 1,
            "sides": 10,
            "growth": {"basis": "slot", "base": 2, "increment": 3},
        }
    )


@pytest.mark.parametrize(
    "extra",
    [
        {"base_slot": 1},
        {"extra_d4_per_slot": 1},
        {"maximum_targets": 6},
        {"requires_visibility": True},
        {"additional_d4_per_slot": True},
        {"base_d4": 0},
    ],
)
def test_recovery_holds_duplicate_incomplete_or_unmodeled_terms(extra):
    with pytest.raises(Review):
        dice(
            {"base_d4": 1, "additional_d4_per_slot": 2, **extra},
            {"minimum_slot": 1},
            1,
            POLICY,
        )
