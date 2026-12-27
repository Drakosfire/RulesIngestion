from semantic_lifting.exposures import schedule
from semantic_lifting.reviewed import Review
import pytest


def test_frequency_is_owned_by_step():
    a = schedule(dict(events=["initial_inside"], frequency="per_event"))
    b = schedule(
        dict(
            movement_triggers=["first_entry_on_turn", "own_turn_ends_in_wall"],
            frequency="per_creature_turn",
        )
    )
    assert a == dict(when=["initial"], once=False)
    assert b == dict(when=["end", "first_entry"], once=True)


@pytest.mark.parametrize(
    "events",
    [[], ["end"], ["first_entry_on_turn", "enters"], ["initial_inside"] * 2, [False]],
)
def test_ambiguous_occurrences(events):
    with pytest.raises(Review):
        schedule(dict(events=events, frequency="per_event"))


def test_automatic_impact_is_explicit_and_can_use_side_distance():
    from semantic_lifting.exposures import exposure

    class Source:
        def concept(self, o, role):
            assert role == "amount"
            return "damage_roll"

        def node(self, key):
            return {}

        def links(self, *args):
            return []

        def mechanics(self, key):
            assert key == "spell_higher_slot_level"
            return dict(effective_level_source="slot_level", scope="this_casting")

    base = dict(
        events=["own_turn_ends_in_wall"],
        frequency="per_event",
        damage_type="Cold",
        automatic=True,
        base_dice=3,
        die_sides=6,
        damage_side_reach_ft=5,
        choose_side=True,
    )

    def read(change):
        return exposure(
            Source(),
            "x",
            base | change,
            dict(base_slot=2, extra_dice_per_slot=2),
            2,
            {},
        )

    assert read({}) == dict(
        when=["end"],
        once=False,
        reach=5,
        pool=dict(
            count=3,
            sides=6,
            kind="Cold",
            growth=dict(basis="slot", base=2, increment=2),
        ),
    )
    for change in [
        dict(automatic=False),
        dict(choose_side=False),
        dict(damage_side_reach_ft=-1),
        dict(other_cost=True),
    ]:
        with pytest.raises(Review):
            read(change)
