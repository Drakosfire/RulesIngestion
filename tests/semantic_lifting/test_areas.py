import pytest
from semantic_lifting import areas
from semantic_lifting.reviewed import Review


def test_first_entry_distinct_from_every_entry():
    for when, expected in [("first_entry_on_turn", "first_entry"), ("enters", "entry")]:
        m = dict(triggers=[when], save="Strength", failed_damage="3d6 Acid")
        s = areas.exposure(None, m, {"saving_throw"})
        assert s["when"] == [expected] and s["pool"]["count"] == 3 and not m


@pytest.mark.parametrize(
    "change",
    [
        dict(save=""),
        dict(maximum_saves_per_creature_per_turn=0),
        dict(triggers=["unknown"]),
        dict(failed_damage="damage"),
        dict(success_divisor=2),
    ],
)
def test_incomplete_save(change):
    m = dict(triggers=["enters"], save="Strength", failed_damage="3d6 Acid")
    with pytest.raises(Review):
        areas.exposure(None, m | change, {"saving_throw"})


def test_geometry_and_growth_cannot_conflict():
    with pytest.raises(Review):
        areas.geometry(dict(shape="sphere", radius_feet=15, base_radius_feet=10), 2)
    with pytest.raises(Review):
        areas.geometry(
            dict(
                shape="sphere",
                radius_feet=15,
                base_slot=3,
                extra_radius_per_slot_feet=10,
            ),
            2,
        )
