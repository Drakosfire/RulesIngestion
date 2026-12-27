import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.subscriptions import dice


def test_native_dice_aliases_and_remaining_obligations():
    fields = dict(
        base_d8=2,
        base_slot=1,
        type="Radiant",
        damage_type="Radiant",
        extra_d8_per_slot=1,
        additional_d8_per_slot=1,
        light=True,
    )
    assert dice(fields, 1) == dict(
        kind="Radiant", count=2, sides=8, growth=dict(base=1, basis="slot", increment=1)
    )
    assert fields == {"light": True}
    with pytest.raises(Review):
        dice(dict(base_d8=1, type="Force", damage_type="Fire"), 1)
    with pytest.raises(Review):
        dice(dict(extra_dice="1d4", base_slot=3, extra_d4_per_slot=2, type="Fire"), 1)
