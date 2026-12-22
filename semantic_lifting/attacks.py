"""Resolve typed roles only. Reuse the damage compiler's growth algebra."""

from semantic_lifting.damage import Damage, positive, scaling
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one


def quantities(r, e, level):
    role = one(
        [
            k
            for k in ("separate_beam_attacks", "cantrip_damage_scaling", "one_per_ray")
            if r.links(e, "uses_concept", k)
        ],
        "attack growth",
    )
    u = r.concept(e, role)
    sides = positive(r.field(e, "mechanics.die_sides" if level else "die_sides"))
    if level:
        require(
            role == "one_per_ray"
            and u == "attack_roll"
            and r.field(e, "target_assignment") == "same_or_different",
            "ray",
        )
        r.node(u)
        m = r.mechanics(e)
        growth = scaling(
            level,
            {
                "extra_dice_per_slot": m["rays_per_higher_slot"],
                "base_slot": m["base_slot"],
            },
            r.mechanics(r.concept(e, "scale_basis")),
            m["base_rays"],
            sides,
        )
        return {
            "count": positive(m["base_rays"]),
            "dice": positive(m["damage_dice_per_hit"]),
            "kind": m["damage_type"],
            "sides": sides,
            "growth": growth,
            "scale": "count",
        }
    require(role != "one_per_ray", "cantrip")
    beams = role == "separate_beam_attacks"
    tiers = r.field(
        u,
        "mechanics."
        + (
            "beams_by_minimum_character_level"
            if beams
            else f"d{sides}_by_minimum_level"
        ),
    )
    growth = scaling(
        0,
        {"dice_at_minimum_character_level": tiers},
        r.mechanics(r.concept(u, "character_level_scaling")),
        tiers["1"],
        sides,
    )
    if beams:
        require(
            r.field(u, "target_assignment") == "same_or_different"
            and r.field(u, "mechanics.separate_attack_rolls"),
            "assignment",
        )
    return {
        "count": tiers["1"] if beams else positive(r.field(e, "attack_count")),
        "dice": positive(r.field(e, "damage_dice_per_hit")) if beams else tiers["1"],
        "kind": r.field(e, "damage_type" if beams else "mechanics.damage_type"),
        "sides": sides,
        "growth": growth,
        "scale": "count" if beams else "dice",
    }


def lower(g, key):
    r = Damage(g, {})
    level = r.field(key, "level")
    e = r.concept(key, "attack_effect")
    require(
        r.field(key, "kind") == "Spell" and e in r.links(key, "has_rule"), "ownership"
    )
    spec = quantities(r, e, level)
    a = r.concept(e, "ranged_spell_attack")
    r.node(r.concept(a, "applicable_structure"))
    start = r.concept(a, "procedure")
    mods = r.single(start, "precedes")
    end = r.single(mods, "precedes")
    hit = r.concept(end, "comparison")
    require(
        "creature" in r.links(start, "uses_concept", "context")
        and "armor_class" in r.links(hit, "uses_concept", "related")
        and r.field(end, "damage_gate") == "hit"
        and r.field(hit, "comparison") == "gte",
        "hit",
    )
    natural = []
    for role in ["automatic_hit", "automatic_miss"]:
        n = r.concept(hit, role)
        require(hit in r.links(n, "exception_to"), "exception")
        natural.append(r.mechanics(n))
    crit = r.mechanics(r.concept(end, "critical_damage"))
    require(
        crit["includes_other_attack_dice"] and crit["modifier_applications"] == 1,
        "critical",
    )
    bonus = r.mechanics(r.concept(mods, "spell_bonus"))
    sheet = r.mechanics(r.concept(mods, "sheet_bonus"))
    require(
        sheet["base"] == 0
        and sheet["adds"]
        == bonus["adds"]
        == ["spellcasting_ability_modifier", "proficiency_bonus"],
        "formula",
    )
    modes = r.concept(mods, "category_rules")
    r.node(r.concept(modes, "stack"))
    signed = {}
    for role, op, types, sign in [
        ("roll_bonus", "adds", "roll_kinds", 1),
        ("roll_penalty", "subtract", "roll_types", -1),
    ]:
        source = r.concept(mods, role)
        data = r.mechanics(source)
        require("attack_roll" in data[types] and data[op] == "1d4", "roll scope")
        owner = one(
            [
                i
                for i in r.links(source, "uses_concept")
                if g.nodes[i].get("kind") == "Spell"
            ],
            "modifier owner",
        )
        r.node(owner)
        signed[owner] = 4 * sign
    feature = r.concept(a, "selected_damage_modifier")
    f = r.mechanics(feature)
    cls = r.concept(feature, "class_source")
    ability = r.field(r.concept(feature, "class_ability"), "mechanics.ability")
    require(
        f["requires_known_damaging_warlock_cantrip"]
        and f["optional_modifier"] == ability
        and f["applies_to"] == "selected_spell_damage_rolls",
        "feature scope",
    )
    cost = r.concept(a, "slot_cast" if level else "free_cast")
    if level:
        limit = r.mechanics(r.single(cost, "turn_limit"))
        require(
            r.mechanics(cost)["requires_slot_at_least_spell_level"]
            and not limit["applies_to_slotless_casts"],
            "slot",
        )
        spec.update(
            price=r.mechanics(cost)["slots_spent_on_cast"],
            limit=limit["slot_spends_for_casting_per_turn"],
        )
    else:
        spec.update(price=r.mechanics(cost)["slots_spent"])
    spec.update(
        op="attack",
        level=level,
        natural=natural,
        critical=crit["dice_rolls_each"],
        signed=signed,
        modes=r.mechanics(modes)["roll_modes"],
        opposed=r.mechanics(r.concept(modes, "cancellation"))["opposed_mode"],
        feature=feature,
        source=cls,
        ability=ability,
        minimum=r.field(feature, "minimum_class_level"),
    )
    return {"id": key, "steps": [spec], "proof": r.proof, "edges": sorted(r.edges)}


def compile_attacks(graph, meta, expected, interactions, rev):
    keys = {e["subject"] for e in graph.edges if e.get("role") == "attack_effect"}
    require(keys == expected, "incomplete catalog")
    routes = [lower(graph, k) for k in sorted(keys)]
    units = {
        i: graph.evidence[i]
        for row in routes
        for ids in row["proof"].values()
        for i in ids
    }
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": "attacks",
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {"routes": routes, "interactions": interactions},
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.attacks", "revision": rev},
        "review": meta["review"],
    }
    return {**body, "canonical_sha256": digest(canonical(body))}
