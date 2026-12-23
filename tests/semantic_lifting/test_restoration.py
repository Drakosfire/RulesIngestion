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


@pytest.mark.parametrize("area", [True, False])
def test_required_group_geometry(area):
    from semantic_lifting.restoration import selection

    node = {"recipients": "chosen"}
    data = {"maximum_targets": 6}
    if area:
        node["visible_origin"] = True
        data.update(origin_range_feet=60, radius_feet=30)
    else:
        data.update(requires_visibility=True, range_feet=60)
    root = {"range": "60 feet"}
    _, visible, group = selection(data, node, root)
    assert visible is not area and group["maximum_targets"] == 6
    for key in data:
        with pytest.raises(Review):
            selection({k: v for k, v in data.items() if k != key}, node, root)
    with pytest.raises(Review):
        selection(dict(data, maximum_targets=7), node, root)
