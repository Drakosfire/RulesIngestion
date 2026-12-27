"""Resolve typed roles only. Reuse the damage compiler's growth algebra."""

from semantic_lifting.damage import Damage, pool, positive, scaling
from semantic_lifting.next_attack import modifier
from semantic_lifting.prevention import melee_hit
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import definition
from semantic_lifting.srd_program import one


def hit_rider(r, e, terms):
    """Consume the fields owned by the hit rule. Never infer a rider from damage."""
    roles = {
        "temporary_speed_reduction": "movement_speed_source",
        "temporary_speed_change_context": "glossary_speed_change_special",
        "expires_by_turn": "initiative_order",
        "hit_recipient": "creature",
    }
    trigger = r.node(e).get("speed_trigger")
    linked = any(r.g.links(e, "uses_concept", role) for role in roles)
    if (
        trigger is None
        and not linked
        and not ({"speed_reduction_feet", "ends"} & terms.keys())
    ):
        return {}
    require(trigger == "hit", "unsupported trigger")
    for role, concept in roles.items():
        require(r.concept(e, role) == concept, role)
        r.node(concept)
    require(
        terms.pop("ends", None) == "start_of_casters_next_turn",
        "unsupported turn boundary",
    )
    return {
        "on_hit": {
            "kind": "reduce_speed",
            "feet": positive(terms.pop("speed_reduction_feet", None)),
            "include_special": True,
            "expires": "source_next_start",
        }
    }


def inline_cantrip(r, e, level):
    """Read a single owner's native dice table independently of its other effects."""
    terms = dict(r.mechanics(e))
    extra = hit_rider(r, e, terms)
    require(
        level == 0
        and type(level) is int
        and positive(r.field(e, "attack_count")) == 1
        and set(terms) == {"damage_type", "dice_by_level", "die_sides"}
        and not any(
            r.links(e, "uses_concept", role)
            for role in (
                "separate_beam_attacks",
                "one_per_ray",
                "cantrip_damage_scaling",
            )
        ),
        "ambiguous inline attack",
    )
    require(
        isinstance(terms["damage_type"], str)
        and terms["damage_type"].strip()
        and positive(terms["die_sides"]) >= 2,
        "damage",
    )
    tiers = terms["dice_by_level"]
    require(isinstance(tiers, dict) and "1" in tiers, "attack tiers")
    growth = scaling(
        0,
        {"dice_at_minimum_character_level": tiers},
        r.mechanics(r.concept(e, "character_level_scaling")),
        tiers["1"],
        terms["die_sides"],
    )
    return {
        "count": 1,
        "dice": tiers["1"],
        "kind": terms["damage_type"],
        "sides": terms["die_sides"],
        "growth": growth,
        "scale": "dice",
        **extra,
    }


def paid_hit(r, e, level):
    data = r.mechanics(e)
    require(
        r.node(e).keys() <= {"id", "type", "claim", "attack_count", "mechanics"}
        and positive(r.field(e, "attack_count")) == 1
        and data.keys()
        == {
            "base_slot",
            "damage_dice_per_hit",
            "die_sides",
            "damage_type",
            "extra_dice_per_slot",
            "until",
        }
        and type(level) is int
        and level > 0
        and data["until"] == "end_caster_next_turn"
        and isinstance(data["damage_type"], str)
        and data["damage_type"].strip(),
        "single hit terms",
    )
    for role, expected in [
        ("hit_recipient", "creature"),
        ("expires_by_turn", "initiative_order"),
    ]:
        require(r.concept(e, role) == expected, role)
        r.node(expected)
    condition = r.concept(e, "on_hit_condition")
    name = r.field(condition, "label")
    require(
        r.field(condition, "kind") == "Condition"
        and isinstance(name, str)
        and name.strip(),
        "condition label",
    )
    term = definition(r, condition, name, data["until"])
    require(term.get("prevents_condition") is True, "missing immunity")
    dice = positive(data["damage_dice_per_hit"])
    sides = positive(data["die_sides"])
    growth = scaling(level, data, r.mechanics(r.concept(e, "scale_basis")), dice, sides)
    return {
        "count": 1,
        "dice": dice,
        "kind": data["damage_type"],
        "sides": sides,
        "growth": growth,
        "scale": "dice",
        "on_hit": {"kind": "condition", **term},
    }


def quantities(r, e, level):
    if r.g.links(e, "uses_concept", "on_hit_condition"):
        return paid_hit(r, e, level)
    if r.g.links(
        e, "uses_concept", "character_level_scaling"
    ) or "speed_trigger" in r.node(e):
        return inline_cantrip(r, e, level)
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


def procedure(r, a):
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
    return mods, natural, crit


def lower(g, key):
    r = Damage(g, {})
    level = r.field(key, "level")
    e = r.concept(key, "attack_effect")
    require(
        r.field(key, "kind") == "Spell" and e in r.links(key, "has_rule"), "ownership"
    )
    melee = bool(g.links(e, "uses_concept", "melee_spell_attack"))
    if r.g.links(e, "uses_concept", "later_amount") or "growth_scope" in r.node(e):
        from semantic_lifting.delayed_damage import lower as delayed

        spec = delayed(r, key, e, attack=True)
    elif "attack_role" in r.node(e) or r.g.links(
        e, "uses_concept", "next_attack_before_caster_turn_end"
    ):
        rider = modifier(r, key, e, hit=True)
        data = r.mechanics(e)
        count, sides = pool(data)
        require(
            not melee
            and positive(r.field(e, "attack_count")) == 1
            and r.node(e).keys()
            == {
                "id",
                "claim",
                "type",
                "mechanics",
                "attack_count",
                "trigger",
                "attack_role",
            }
            and data.keys()
            == {
                f"base_d{sides}",
                "base_slot",
                "damage_type",
                "deadline",
                f"extra_d{sides}_per_slot",
                "next_attack",
                "range_feet",
            }
            and data["damage_type"]
            in [row[0] for row in r.field("glossary_damage_types_table", "rows")],
            "hit terms",
        )
        growth = scaling(
            level, data, r.mechanics(r.concept(e, "slot_scaling")), count, sides
        )
        spec = {
            "count": 1,
            "dice": count,
            "sides": sides,
            "kind": data["damage_type"],
            "growth": growth,
            "scale": "dice",
            "on_hit": rider,
        }
    else:
        spec = melee_hit(r, key, e, level) if melee else quantities(r, e, level)
    if spec.get("on_hit", {}).get("kind") == "condition":
        require(
            r.links(key, "has_rule") == {e}
            and r.field(key, "duration") == "Instantaneous"
            and r.field(key, "casting_time") == "Action"
            and r.field(key, "range")
            and r.field(key, "components"),
            "attack header",
        )
    a = r.concept(e, "melee_spell_attack" if melee else "ranged_spell_attack")
    mods, natural, crit = procedure(r, a)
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
