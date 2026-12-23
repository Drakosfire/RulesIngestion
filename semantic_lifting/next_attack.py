"""Compile a consumable attack modifier from its native triggering relationship."""

from semantic_lifting.reviewed import require


def modifier(r, key, e, *, hit):
    root = r.node(key)
    rule = r.node(e)
    require(
        root.get("kind") == "Spell"
        and root.get("casting_time") == "Action"
        and root.get("components")
        and r.links(key, "has_rule") == {e}
        and key in r.links(e, "uses_concept"),
        "owner",
    )
    fields = r.mechanics(e) if hit else rule
    distance = fields.get("range_feet")
    require(
        type(distance) is int
        and distance > 0
        and root.get("range") == f"{distance} feet",
        "range",
    )
    unqualified = [
        edge["object"]
        for edge in r.g.edges
        if edge["subject"] == e
        and edge["predicate"] == "uses_concept"
        and "role" not in edge
    ]
    require(
        sorted(unqualified)
        == sorted([key, "spell_higher_slot_level" if hit else "saving_throw"]),
        "native rule ownership",
    )
    if hit:
        native = "next_attack_before_caster_turn_end"
        mode = "advantage"
        actor = "defender"
        trigger = "hit"
        deadline = "end_of_casters_next_turn"
        require(
            root.get("duration") == "1 round"
            and fields.get("next_attack") == "Advantage",
            "hit deadline",
        )
    else:
        native = "failed_save_next_attack"
        mode = "disadvantage"
        actor = "attacker"
        trigger = "failed_save"
        deadline = "end_of_recipients_next_turn"
        require(
            root.get("duration") == "Instantaneous"
            and rule.get("perception") == "see_or_hear",
            "eligibility",
        )
    require(
        rule.get("trigger") == trigger
        and rule.get("attack_role") == actor
        and fields.get("deadline") == deadline,
        "next roll",
    )
    for role, obj in [
        (native, mode),
        ("expires_by_turn", "initiative_order"),
        ("amount", "damage_roll"),
        ("nonstacking", "advantage_no_stack"),
        ("cancellation", "advantage_cancel"),
        ("hit_recipient" if hit else "save_recipient", "creature"),
    ]:
        require(r.concept(e, role) == obj, role)
        r.node(obj)
    require(r.mechanics("damage_roll") == {"minimum_damage": 0}, "damage policy")
    expected = {
        mode,
        "initiative_order",
        "damage_roll",
        "advantage_no_stack",
        "advantage_cancel",
        "creature",
        key,
    }
    expected.update(
        {"glossary_spell_attack", "spell_higher_slot_level"}
        if hit
        else {"saving_throw", "multi_cantrip_scaling", r.concept(e, "save_ability")}
    )
    uses = [
        edge
        for edge in r.g.edges
        if edge["subject"] == e and edge["predicate"] == "uses_concept"
    ]
    require(
        len(uses) == len(expected) + int(hit)
        and r.links(e, "uses_concept") == expected,
        "competing consequence",
    )
    return {"kind": "next_attack", "role": actor, "mode": mode, "until": deadline}
