from hashlib import sha256

import pytest

from mechanical_definitions.combat_export import catalog_row
from semantic_lifting.reviewed import Review


def sample():
    return (
        {"name": "Opaque", "level": 0, "classes": ["warlock", "wizard"]},
        {
            "id": "root",
            "steps": [
                {
                    "op": "attack",
                    "kind": "Force",
                    "level": 0,
                    "price": 0,
                    "growth": {"basis": "character"},
                    "source": "warlock",
                    "ability": "Charisma",
                    "feature": "optional",
                }
            ],
        },
        {"spells": [{"name": "Opaque", "page": 42}], "anchors": {}},
    )


def test_profile_is_independent_of_feature_and_id():
    node, route, book = sample()
    book["anchors"][sha256(b"opaque").hexdigest()] = {"level": 0, "page": 12}
    row = catalog_row(node, route, book)
    assert row["action"] == "root" and row["references"] == [
        "SRD 5.2.1 42",
        "PHB-2024 12",
    ]
    grants = {g["source"]: g for g in row["grants"]}
    assert grants["Wizard"] == {
        "caster": "wizard",
        "source": "Wizard",
        "ability": "Intelligence",
    }
    assert grants["Warlock"]["feature"] == "optional"
    assert "feature" not in grants["Eldritch Invocations"]


def test_ambiguous_or_unsupported():
    node, route, book = sample()
    node["classes"] = ["unknown"]
    with pytest.raises(Review, match="unsupported"):
        catalog_row(node, route, book)
    book["spells"] *= 2
    with pytest.raises(ValueError):
        catalog_row(node, route, book)
    route["steps"][0].update(
        level=2, price=1, limit=1, growth={"basis": "slot", "base": 2}
    )
    node.update(level=2, classes=["wizard"])
    book["spells"].pop()
    assert catalog_row(node, route, book)["slots"] == [2, 3]
    route["steps"][0]["level"] = node["level"] = 1
    with pytest.raises(Review, match="pool"):
        catalog_row(node, route, book)
    route["steps"][0]["growth"]["base"] = 1
    assert catalog_row(node, route, book)["slots"] == [1, 2, 3]
    route["steps"][0]["price"] = 2
    with pytest.raises(Review, match="pool"):
        catalog_row(node, route, book)


def test_save_profile_uses_projected_geometry_and_payment():
    from mechanical_definitions.combat_export import save_row

    node, route, book = sample()
    node.update(
        casting_time="Action", duration="Instantaneous", components="V", range="Touch"
    )
    step = route["steps"][0]
    step.update(
        op="save_damage",
        target="area_members",
        ability="dexterity",
        radius=9,
        concentration=False,
        damage={
            "scope": "simultaneous",
            "growth": {"basis": "character", "tiers": [[1, 2]]},
            "sides": 8,
            "damage_type": "Cold",
        },
    )
    row = save_row(node, route, book)
    assert row["save"] == {
        "ability": "dexterity",
        "radius": 9,
        "components": "V",
        "range": "Touch",
    }
    assert [g["source"] for g in row["grants"]] == ["Wizard"]
    term = {"kind": "frozen_statue", "until": "thawed"}
    step["damage"]["on_death"] = term
    assert save_row(node, route, book)["save"]["on_death"] == term
    step["damage"]["on_death"] = {**term, "until": "next_turn"}
    with pytest.raises(Review, match="death outcome"):
        save_row(node, route, book)
    del step["damage"]["on_death"]
    step["damage"]["area_effect"] = {
        "condition": "burning",
        "requires": ["flammable"],
        "exclude": ["worn", "carried"],
    }
    with pytest.raises(Review, match="missing shape"):
        save_row(node, route, book)
    step.update(shape="cone", extent=15)
    save = save_row(node, route, book)["save"]
    assert (
        "radius" not in save
        and save["extent"] == 15
        and save["area_effect"]["condition"] == "burning"
    )
    for key in ["shape", "extent"]:
        del step[key]
    del step["damage"]["area_effect"]
    step.update(shape="line", extent=75, width=10)
    with pytest.raises(Review, match="line width"):
        save_row(node, route, book)
    del step["radius"]
    projected = save_row(node, route, book)["save"]
    assert (
        projected["width"] == 10
        and projected["extent"] == 75
        and "area_effect" not in projected
        and "radius" not in projected
    )
    for bad in (0, True, None, "10"):
        step["width"] = bad
        with pytest.raises(Review, match="line width"):
            save_row(node, route, book)
    for field in ("shape", "extent", "width"):
        del step[field]
    step["radius"] = 9
    step["price"] = 1
    with pytest.raises(Review, match="unsupported"):
        save_row(node, route, book)
    node.update(classes=["cleric"], level=3)
    step.update(target="single", level=3, turn_limit=1)
    step["damage"].update(scope="one", growth={"basis": "slot", "base": 3})
    row = save_row(node, route, book)
    assert row["slots"] == list(range(3, 10))
    assert row["save"]["radius"] is None and row["grants"][0]["ability"] == "Wisdom"
    step.update(price=0, concentration=True)
    with pytest.raises(Review, match="unsupported"):
        save_row(node, route, book)


def test_recovery_grant_requires_supported_class_ability():
    from mechanical_definitions.combat_export import recovery_row
    from semantic_lifting.srd_program import Slice

    node, route, book = sample()
    node.update(classes=["cleric"], level=1)
    route["steps"] = [{"op": "restore_hp", "level": 1}]
    provider = {"mechanics": {"ability": "Wisdom"}}
    graph = Slice(
        {"root": node, "cleric_spell_ability": provider},
        [
            {
                "subject": "cleric_spell_ability",
                "predicate": "supported_by",
                "object": "unit",
            }
        ],
        {"unit": {}},
    )
    row = recovery_row(graph, route, book)
    assert row["slots"] == list(range(1, 10)) and row["grants"] == [
        {"caster": "cleric", "source": "Cleric", "ability": "Wisdom"}
    ]
    assert row["recovery"] and "save" not in row
    graph.evidence.clear()
    with pytest.raises(Review):
        recovery_row(graph, route, book)


def test_conflicting_optional_anchor_cannot_authorize_cast():
    from hashlib import sha256

    from mechanical_definitions.combat_export import references

    anchor = {"page": 30, "level": 5}
    book = {
        "spells": [{"name": "Test", "page": 2}],
        "anchors": {sha256(b"test").hexdigest(): anchor},
    }
    assert references({"name": "Test"}, 3, book)[1] == ["SRD 5.2.1 2"]
    assert references({"name": "Test"}, 5, book)[1] == ["SRD 5.2.1 2", "PHB-2024 30"]


def test_fixed_ranged_union_requires_complete_matching_dimensions():
    from mechanical_definitions.combat_export import save_row

    node, route, book = sample()
    node.update(
        level=5,
        classes=["cleric"],
        casting_time="Action",
        duration="Instantaneous",
        components="V",
        range="90 feet",
    )
    step = route["steps"][0]
    step.update(
        level=5,
        price=1,
        turn_limit=1,
        op="save_damage",
        target="area_members",
        ability="dexterity",
        shape="adjacent_cubes",
        extent=15,
        maximum_cubes=3,
        range_feet=90,
        concentration=False,
        damage={
            "scope": "simultaneous",
            "growth": {"basis": "fixed", "base": 5},
            "sides": 8,
            "damage_type": "Cold",
        },
    )
    row = save_row(node, route, book)
    assert row["slots"] == [5, 6, 7, 8, 9]
    assert row["save"]["maximum_cubes"] == 3
    assert row["save"]["range_feet"] == 90
    for change in (
        {"maximum_cubes": 1},
        {"range_feet": 60},
        {"shape": "cube"},
        {"radius": 10},
    ):
        with pytest.raises(Review):
            save_row(node, dict(route, steps=[{**step, **change}]), book)


def test_timed_attack_includes_range_components_and_hit_terms():
    node, route, book = sample()
    terms = {
        "kind": "reduce_speed",
        "feet": 15,
        "expires": "source_next_start",
        "include_special": True,
    }
    route["steps"][0]["on_hit"] = terms
    node.update(
        casting_time="Action", duration="Instantaneous", range="90 feet", components="S"
    )
    result = catalog_row(node, route, book)
    assert (result["range"], result["components"], result["on_hit"]) == (
        "90 feet",
        "S",
        terms,
    )
    for field in ["range", "components", "duration", "casting_time"]:
        with pytest.raises(Review):
            catalog_row({k: v for k, v in node.items() if k != field}, route, book)


def test_condition_metadata_requires_supported_grant_and_no_damage():
    from mechanical_definitions.combat_export import condition_row

    node = {
        "name": "Opaque",
        "classes": ["wizard"],
        "level": 2,
        "range": "Self",
        "components": "V",
    }
    step = {
        "op": "save_condition",
        "level": 2,
        "range": "Self",
        "components": "V",
        "ability": "Wisdom",
        "target": "simultaneous",
        "cone_feet": 30,
        "on_failure": {"name": "Veil"},
    }
    route = {"id": "opaque", "steps": [step]}
    book = {"spells": [{"name": "Opaque", "page": 10}], "anchors": {}}
    row = condition_row(node, route, book)
    assert row["slots"] == list(range(2, 10)) and "type" not in row
    assert row["save"]["ability"] == "wisdom" and row["save"]["extent"] == 30
    with pytest.raises(Review):
        condition_row({**node, "classes": ["bard"]}, route, book)
    for change in (
        {"level": 3},
        {"damage": {}},
        {"on_failure": None},
        {"target": "single"},
    ):
        with pytest.raises(Review):
            condition_row(node, {**route, "steps": [{**step, **change}]}, book)


def test_temporary_grant_requires_self_and_supported_class():
    from mechanical_definitions.combat_export import temporary_row

    node, route, book = sample()
    node.update(
        classes=["wizard"], level=1, range="Self", casting_time="Action", components="V"
    )
    route["steps"] = [
        {
            "op": "grant_temporary_hp",
            "target": "caster",
            "range": "Self",
            "level": 1,
            "casting_time": "Action",
            "components": "V",
        }
    ]
    row = temporary_row(node, route, book)
    assert (
        row["temporary"]
        and "recovery" not in row
        and row["slots"] == list(range(1, 10))
    )
    for change in [{"classes": ["sorcerer"]}, {"range": "Touch"}, {"level": 2}]:
        with pytest.raises(Review, match="temporary grant"):
            temporary_row({**node, **change}, route, book)


def test_secondary_choices_keep_first_identity_and_undo_bound():
    from mechanical_definitions.combat_export import save_row

    node, route, book = sample()
    node.update(
        level=7,
        casting_time="Action",
        duration="Instantaneous",
        components="S",
        range="90 feet",
    )
    selection = {
        "first_range_feet": 90,
        "first_visible_required": True,
        "unique_targets": True,
        "secondary_from_first_feet": 40,
        "base_secondary_count": 2,
        "extra_secondary_per_slot": 2,
        "base_slot": 7,
        "target_kinds": ["creature", "object"],
    }
    step = route["steps"][0]
    step.update(
        op="save_damage",
        level=7,
        price=1,
        turn_limit=1,
        target="selected_recipients",
        ability="dexterity",
        concentration=False,
        damage={
            "scope": "simultaneous",
            "damage_type": "Cold",
            "growth": {"basis": "fixed", "base": 7},
            "direct": {"visible": False},
            "selection": selection,
        },
    )
    row = save_row(node, route, book)
    assert row["save"]["selection"] == selection and row["save"]["radius"] is None
    for field, value in [
        ("first_range_feet", 120),
        ("first_visible_required", False),
        ("unique_targets", False),
        ("extra_secondary_per_slot", 3),
        ("base_slot", 6),
    ]:
        step["damage"]["selection"] = {**selection, field: value}
        with pytest.raises(Review, match="selected recipients"):
            save_row(node, route, book)


@pytest.mark.parametrize(
    ("cls", "ability"), [("cleric", "wisdom"), ("bard", "charisma")]
)
def test_accepted_list_profiles_follow_evidence(cls, ability):
    from mechanical_definitions.combat_export import list_profile
    from semantic_lifting.srd_program import Slice

    table = f"{cls}_cantrip_list_p1"
    provider = cls + "_spell_ability"
    graph = Slice(
        {
            "root": {
                "classes": [cls],
                "name": "Opaque",
                "school": "Sample",
                "level": 0,
            },
            provider: {},
            table: {"columns": ["Spell", "School"], "rows": [["Opaque", "Sample"]]},
        },
        [
            {
                "subject": "root",
                "predicate": "uses_concept",
                "object": table,
                "role": "spell_list_membership_preparation_not_asserted",
            },
            {"subject": "root", "predicate": "uses_concept", "object": cls},
            *[
                {"subject": provider, "predicate": "uses_concept", "object": key}
                for key in [cls, ability]
            ],
            *[
                {"subject": key, "predicate": "supported_by", "object": "ref"}
                for key in [provider, table]
            ],
        ],
        {"ref": {}},
    )
    assert list_profile(graph, "root") == {cls: ability.title()}
    for edge in graph.edges:
        with pytest.raises(Review):
            list_profile(
                Slice(
                    graph.nodes, [e for e in graph.edges if e != edge], graph.evidence
                ),
                "root",
            )
    graph.nodes[table]["rows"] *= 2
    with pytest.raises(Review, match="spell list"):
        list_profile(graph, "root")


@pytest.mark.parametrize("attack", [True, False])
def test_later_damage_requires_reciprocal_wizard_identity_and_separate_pool(attack):
    from mechanical_definitions.combat_export import save_row
    from semantic_lifting.srd_program import Slice

    node, route, book = sample()
    node.update(
        level=2,
        school="Opaque school",
        classes=["wizard"],
        range="90 feet",
        duration="Instantaneous",
        casting_time="Action",
        components="S",
    )
    table = "wizard_level2_spell_list"
    nodes = {
        "root": node,
        table: {"columns": ["Spell", "School"], "rows": [["Opaque", "Opaque school"]]},
        "wizard_ability": {
            "ability": "INT",
            "feature_scope": "wizard_spellcasting",
            "ability_kind": "fixed",
        },
    }
    edges = [
        {"subject": s, "predicate": p, "role": r, "object": o}
        for s, p, r, o in [
            ("root", "uses_concept", "listed_in_not_prepared", table),
            (
                table,
                "uses_concept",
                "listed_spell_identity_not_grant_or_preparation",
                "root",
            ),
            ("wizard_ability", "uses_concept", "source", "wizard"),
            ("root", "uses_concept", "source", "wizard"),
            (table, "supported_by", "evidence", "list"),
            ("wizard_ability", "supported_by", "evidence", "ability"),
        ]
    ]
    graph = Slice(nodes, edges, {"ability": {}, "list": {}})
    growth = {"basis": "slot", "base": 2, "increment": 1}
    later = {
        "base": 3,
        "sides": 6,
        "growth": growth if attack else {"basis": "fixed", "base": 2},
        "damage_type": "Force",
        "when": "end_target_next_turn",
        "trigger": "hit" if attack else "failed_save",
    }
    half = {"kind": "floor", "divisor": 2}
    step = route["steps"][0]
    step.update(level=2, price=1)
    if attack:
        later["critical"] = "ask_damage_dice_scope"
        step.update(limit=1, growth=growth, sides=6, miss=half, delayed=later)
    else:
        step.update(
            op="save_damage",
            target="area_members",
            turn_limit=1,
            concentration=False,
            radius=10,
            ability="dexterity",
            damage={
                "damage_type": "Force",
                "growth": growth,
                "scope": "simultaneous",
                "sides": 6,
                "success": half,
                "delayed": later,
            },
        )

    def emit(g=graph):
        return (catalog_row if attack else save_row)(node, route, book, g)

    row = emit()
    assert row["slots"] == list(range(2, 10))
    assert row.get("save", row)["delayed"] == later
    for i in range(len(edges)):
        with pytest.raises(Review):
            emit(Slice(nodes, edges[:i] + edges[i + 1 :], graph.evidence))
    for change in [
        {"base": False},
        {"damage_type": "Acid"},
        {"when": "end_caster_next_turn"},
        {"growth": {}},
    ]:
        original = later.copy()
        later.update(change)
        with pytest.raises(Review):
            emit()
        later.update(original)
    nodes[table]["rows"] *= 2
    with pytest.raises(Review):
        emit()
