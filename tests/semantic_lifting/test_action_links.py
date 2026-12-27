from itertools import permutations
import pytest
from semantic_lifting.action_links import link, recovery, activation, scaled_pool
from semantic_lifting.reviewed import Review
from semantic_lifting.damage import Damage
from semantic_lifting.srd_program import Slice


def test_one_outcome_shape_and_an_explicit_dependency():
    row = dict(entry={}, pool={}, next={})
    for name in ["attack", "save"]:
        assert link([(name, row)]) == {name: row}
        with pytest.raises(Review):
            link([(name, dict(entry={}, recover={}, next={}))])
    pair = [("attack", row), ("save", row), ("after", "attack_resolved")]
    for variant in permutations(pair):
        assert link(variant) == dict(pair)
    for bad in (
        [],
        pair[:2],
        pair[:2] + [("after", "hit")],
        pair + pair,
        [("repeat", {})],
    ):
        with pytest.raises(Review):
            link(bad)


def test_amount_and_turn_are_independent():
    nodes = {
        "effect": dict(
            recovery_recipient="caster",
            recovery_basis="damage_taken",
            target_assignment="same_or_different",
            damage_type="Force",
        ),
        "clock": dict(mechanics=dict(cap="maximum_hp", excess="lost")),
        "fraction_round_down": {},
        "magic_action": {},
        "spell_higher_slot_level": dict(
            mechanics=dict(effective_level_source="slot_level", scope="this_casting")
        ),
    }
    edges = [dict(subject=k, predicate="supported_by", object="u") for k in nodes]
    for role, key in [
        ("recovery_context", "clock"),
        ("fraction_policy", "fraction_round_down"),
        ("caster_turn_repeat_until_spell_ends", "magic_action"),
        (None, "spell_higher_slot_level"),
    ]:
        edges.append(
            dict(subject="effect", predicate="uses_concept", object=key, role=role)
        )
    route = Damage(Slice(nodes, edges, {"u": {}}), {})
    data = dict(
        base_slot_level=2, extra_dice_per_slot_level=2, base_dice=1, die_sides=8
    )
    assert (
        scaled_pool(route, "effect", data, 2)["growth"]["increment"] == 2 and not data
    )
    assert recovery(route, "effect", dict(healing_damage_divisor=3))["divisor"] == 3
    assert activation(
        route, "effect", dict(repeat_action="Magic"), dict(concentration=True)
    )["retarget"]
    nodes["effect"]["recovery_basis"] = "raw_roll"
    with pytest.raises(Review):
        recovery(route, "effect", dict(healing_damage_divisor=2))
    with pytest.raises(Review):
        activation(route, "effect", dict(repeat_action="Magic"), None)
