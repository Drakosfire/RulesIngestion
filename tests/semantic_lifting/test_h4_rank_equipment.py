import pytest
from semantic_lifting.rank_equipment import grant, match
from semantic_lifting.reviewed import Review


def fleet():
    return {
        "line": dict(category="Rigging", kind="weapon", traits=[]),
        "sail": dict(category="Rigging", kind="weapon", traits=["Canvas"]),
        "mast": dict(category="Rigging", kind="weapon", traits=["Wood"]),
        "hull": dict(category="Rigging", kind="armor", traits=[]),
        "gun": dict(category="Gunnery", kind="weapon", traits=["Wood"]),
    }


def test_property_filters_are_local_to_their_family():
    items = fleet()
    assert match(items, {"Rigging": ["Wood", "Canvas"]}, []) == ["mast", "sail"]
    assert match(items, {"Rigging": []}, ["Rigging"]) == [
        "hull",
        "line",
        "mast",
        "sail",
    ]
    assert match(items, {}, []) == []
    for rules in [
        {"Rigging": ["Cloth"]},
        {"Rigging": ["Wood", "Wood"]},
        {"Gunnery": ["Canvas"]},
        {"Gunnery": "Wood"},
        {"Missing": []},
    ]:
        with pytest.raises(Review):
            match(items, rules, [])


def test_delegation_requires_an_explicit_core_column():
    base = ["Light"]
    assert grant({}, base) == ({}, [])
    assert grant({"core_traits": ["Armor Training"]}, base) == ({}, base)
    assert grant(
        {"core_traits": ["Armor Training"], "armor_training": "Light armor"}, base
    ) == ({}, base)
    assert grant(
        {"armor_training": ["Shields"], "weapon_proficiencies": ["Martial"]}, base
    ) == ({"Martial": []}, ["Shield"])
    for invalid in [
        dict(core_traits=["Armor Training"], armor_training="Heavy"),
        dict(weapon_proficiency="Martial", weapon_proficiencies=["Martial"]),
        dict(armor_training=[]),
        dict(weapon_proficiency=False),
        dict(weapon_proficiencies=["Martial", "Martial"]),
    ]:
        with pytest.raises(Review):
            grant(invalid, base)
