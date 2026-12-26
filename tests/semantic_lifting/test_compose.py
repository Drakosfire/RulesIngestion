import pytest
from semantic_lifting.compose import combined_damage, damage_terms, intercept
from semantic_lifting.reviewed import Review


def test_independent_damage_shape():
    terms = dict(
        base_slot=3,
        range_feet=40,
        save="Wisdom",
        base_force_d8=2,
        extra_force_d8_per_slot=2,
    )
    roles = dict(recipient="selected", save_recipients="target", success="none")

    def lower():
        return combined_damage(
            None, "opaque", roles, terms, {"saving_throw"}, dict(level=3, feet=40)
        )

    save, damage = lower()
    assert save["ability"] == "Wisdom" and save["radius"] is None
    assert damage["kind"] == "Force" and damage["growth"] == 2
    assert damage["sides"] == 8 and damage["divisor"] is None
    terms["other_condition"] = True
    with pytest.raises(Review):
        lower()


def test_reject_conflicting_pools():
    with pytest.raises(Review):
        damage_terms(dict(base_d4=1, base_d6=2))


def test_must_consume_replacement():
    with pytest.raises(Review):
        intercept(
            dict(recipient="selected", before="drop_to_zero"),
            dict(ends_ward=False, trigger_hp=0, replacement_hp=1),
        )
