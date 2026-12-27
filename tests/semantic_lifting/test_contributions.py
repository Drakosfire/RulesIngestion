import pytest

from semantic_lifting.contributions import defenses, read_rolls, subscriptions, strings
from semantic_lifting.reviewed import Review


def test_removal_and_modifier_do_not_consume_each_others_inputs():
    facts = dict(conditions_ended=["Test"], save_advantage=["Test"])
    refs = {"glossary_test", "advantage"}
    branch = {}
    defenses(None, facts, refs, branch, {})
    rolls, choices = read_rolls(None, facts, {}, refs)
    assert branch == {"remove": ["Test"]}
    assert rolls == [
        dict(event="save", role="actor", mode="advantage", purposes=["Test"])
    ]
    assert not choices and not facts and not refs


def test_perception_applies_to_incoming_roll():
    facts = dict(
        incoming_attacks="disadvantage",
        excluded_perception=["Test"],
        attack_modifier="Disadvantage",
    )
    scope = dict(incoming="disadvantage")
    refs = {"attack_roll", "creature", "disadvantage", "glossary_test"}
    with pytest.raises(Review):
        read_rolls(None, facts.copy(), scope.copy(), refs - {"glossary_test"})
    rolls, _ = read_rolls(None, facts, scope, refs)
    assert rolls == [
        dict(event="attack", role="target", mode="disadvantage", except_senses=["Test"])
    ]
    assert not scope and not facts and not refs


def test_release_is_recipient_scoped_and_requires_explicit_relationships():
    m = dict(source_roles_end=["caster", "ally"])
    assert subscriptions(None, m, set()) == [
        dict(
            event="damage",
            role="target",
            from_roles=["ally", "caster"],
            release="recipient",
        )
    ]
    assert not m
    for roles in ([], ["unknown"], ["ally", "ally"]):
        with pytest.raises(Review):
            subscriptions(None, dict(source_roles_end=roles), set())


@pytest.mark.parametrize("values", [None, "all", [], ["a", "a"], [1], [" "]])
def test_closed_choices(values):
    with pytest.raises(Review):
        strings(values)
