"""Offline linker for save outcomes. Inputs are reviewed facts, never op lists."""

from semantic_lifting.damage import pool, positive, scaling
from semantic_lifting.reviewed import require
from semantic_lifting.save_grant import sensory
from semantic_lifting.srd_program import one

ABILITIES = "Strength Dexterity Constitution Intelligence Wisdom Charisma".split()


def take(facts, *keys):
    k = one((k for k in keys if k in facts), "missing or ambiguous " + str(keys))
    return facts.pop(k)


def delivery(fields, roles, spec):
    kind = take(roles, "delivery")
    if kind == "sphere":
        require(spec["feet"] is not None, "missing range")
        return dict(kind=kind, radius=positive(take(fields, "radius_feet")))
    if kind == "cone":
        require(spec["feet"] == 0, "cone origin")
        return dict(kind=kind, radius=positive(take(fields, "cone_feet")))
    require(kind == "single" and spec["feet"], "unknown delivery")
    visible = take(roles, "requires_visible")
    require(type(visible) is bool, "visibility")
    return dict(kind=kind, visible=visible)


def amount(r, fields, level, growth):
    """Consume one pool, using the existing pool and higher-slot readers."""
    if "damage_dice" in fields:
        require("base_dice" not in fields, "duplicate pool")
        fields["base_dice"] = fields.pop("damage_dice")
    dice = {
        k: fields.pop(k)
        for k in list(fields)
        if k.startswith("base_d") or k == "die_sides"
    }
    count, sides = pool(dice)
    inc = 0
    if growth is not None:
        scale = scaling(
            level, growth, r.mechanics("spell_higher_slot_level"), count, sides
        )
        require(len(growth) == 2 and scale["basis"] == "slot", "unused growth")
        inc = scale["increment"]
    damage_type = take(fields, "damage_type")
    require(isinstance(damage_type, str) and damage_type.strip(), "damage type")
    divisor = positive(take(fields, "success_divisor"))
    require(divisor == 2, "unreviewed fraction")
    r.node("fraction_round_down")
    return dict(kind=damage_type, count=count, sides=sides, growth=inc, divisor=divisor)


def interval(r, fields, spec):
    clocks = []
    if spec["duration"]:
        clocks.append(dict(rounds=spec["duration"]["rounds"]))
    if "condition_minutes" in fields:
        seconds = r.field("combat_round_duration", "mechanics.approx_seconds")
        require(seconds == 6, "unverified clock")
        clocks.append(
            dict(rounds=positive(fields.pop("condition_minutes")) * 60 // seconds)
        )
    if "until" in fields:
        require(fields.pop("until") == "end_caster_next_turn", "boundary")
        clocks.append(dict(until="end_caster_next_turn"))
    require(len(clocks) == 1, "grant clock")
    return clocks[0]


def definition(r, owner, fields, expected):
    if "initial_failure_penalties" in fields:
        expected.add(("disadvantage", "failed_save_checks_and_attack_rolls"))
        r.node("disadvantage")
        penalties = fields.pop("initial_failure_penalties")
        require(penalties == ["ability_check", "attack_roll"], "unknown penalties")
        return dict(
            id=owner,
            attack_roll_modifiers=["outgoing_disadvantage"],
            ability_check_modifiers=["disadvantage"],
        )
    label = take(fields, "failed_condition", "failure_condition")
    concept = r.concept(owner, "failed_save_condition")
    expected.add((concept, "failed_save_condition"))
    term = sensory(r, concept)
    require(term["name"] == label, "wrong condition")
    return dict(id=concept, **term)


def link(parts):
    """One producer per port. Never execute according to insertion order."""
    ports = {}
    for name, value in parts:
        require(name not in ports, "multiple providers")
        ports[name] = value
    require("entry" in ports and ("grant" in ports or "pool" in ports), "empty result")
    require(
        ports.keys()
        <= {"entry", "grant", "pool", "retry", "on_repeat_failure", "audience"},
        "unknown port",
    )
    require("retry" not in ports or "grant" in ports, "orphan subscription")
    require(
        "on_repeat_failure" not in ports
        or ({"retry", "pool"} <= ports.keys() and ports["on_repeat_failure"] == "pool"),
        "unbound repeat",
    )
    require("audience" not in ports or "grant" in ports, "unbound audience")
    return dict(sorted(ports.items()))


def scope(roles, providers):
    """An omitted fact is not evidence of absence at a consumer boundary."""
    parts = []
    if "grant" in providers:
        audience = take(roles, "audience")
        require(audience in ("recipient", "unrestricted"), "audience scope")
        if audience == "recipient":
            parts.append(("audience", audience))
    if {"retry", "pool"} <= providers:
        repeat = take(roles, "repeat_damage")
        require(repeat in ("none", "same_formula"), "unknown pool")
        if repeat == "same_formula":
            parts.append(("on_repeat_failure", "pool"))
    return parts


def compile_terms(r, key, owners, spec):
    require(
        spec["level"] > 0 and spec["window"] is None and "mechanics" not in r.node(key),
        "root obligations",
    )
    providers = {}
    for owner in owners:
        parents = [
            e["subject"]
            for e in r.g.edges
            if e["predicate"] == "has_rule" and e["object"] == owner
        ]
        require(parents == [key], "ambiguous owner")
        role = r.field(owner, "semantics")
        name = "growth" if role == {"growth": "damage"} else "effect"
        require(name not in providers, "ambiguous owner role")
        providers[name] = owner
    owner = providers.get("effect")
    require(owner is not None, "missing effect")
    growth = None
    if extra := providers.get("growth"):
        require(
            r.links(extra, "uses_concept") == {key, "spell_higher_slot_level"},
            "growth links",
        )
        growth = r.mechanics(extra)
    roles = dict(r.field(owner, "semantics"))
    fields = dict(r.mechanics(owner))
    for k, v in roles.pop("facts", {}).items():
        require(k not in fields, "conflicting fact")
        fields[k] = v
    expected = {(key, None), ("saving_throw", None)}
    r.node("saving_throw")
    subject = delivery(fields, roles, spec)
    if "range_feet" in fields:
        require(fields.pop("range_feet") == spec["feet"], "range conflict")
    ability = take(fields, "save", "save_ability")
    require(ability in ABILITIES, "saving ability")
    parts = [("entry", dict(ability=ability, subject=subject))]
    if subject["kind"] == "sphere":
        shape = roles.pop("shape_role", None)
        require(shape in (None, "spell_area_shape", "area_shape"), "unknown shape role")
        expected.add(("sphere", shape))
        r.node("sphere")
    elif subject["kind"] == "cone":
        expected.update(
            {
                ("glossary_cone", "area_shape"),
                ("turn", None),
                ("spell_duration_types", None),
            }
        )
        r.node("glossary_cone")
    if "creature" in r.links(owner, "uses_concept"):
        expected.add(("creature", None))
        r.node("creature")
    if "success_divisor" in fields:
        role = take(roles, "rounding_role")
        require(
            role
            in ("successful_save_rounding_context", "initial_save_rounding_context"),
            "rounding role",
        )
        expected.add(("fraction_round_down", role))
        parts.append(("pool", amount(r, fields, spec["level"], growth)))
    else:
        require(growth is None, "unused growth")
    if {
        "initial_failure_penalties",
        "failed_condition",
        "failure_condition",
    } & fields.keys():
        term = definition(r, owner, fields, expected)
        parts.append(("grant", dict(definition=term, clock=interval(r, fields, spec))))
    else:
        require(spec["duration"] is None, "unused lifetime")
    if "repeat_timing" in fields:
        require(
            fields.pop("repeat_timing") == "end_of_affected_creatures_turn",
            "unknown timing",
        )
        release = take(roles, "success_ends")
        require(release in ("recipient", "cast"), "release scope")
        parts.append(("retry", dict(event="turn_end", success=release)))
    parts.extend(scope(roles, {name for name, _ in parts}))
    holds = []
    if "dispels_spell_darkness" in fields:
        require(fields.pop("dispels_spell_darkness") is True, "unverified dispel")
        role = "example_spell_darkness_dispelled"
        example = r.concept(owner, role)
        require(r.field(example, "kind") == "Spell", "dispel reference")
        expected.add((example, role))
        holds.append("dispel_spell_darkness")
    # A later revision qualifies the same claims for batch resolution.
    # Accept only the complete, corroborating set for each known contract.
    if r.links(owner, "uses_concept", "resolution"):
        expected.add(("saving_throw", "resolution"))
        if subject["kind"] == "cone":
            require(
                "grant" in dict(parts)
                and dict(parts)["grant"]["clock"].get("until")
                == "end_caster_next_turn",
                "turn disagreement",
            )
            expected.add(("initiative_order", "expires_by_turn"))
        elif subject["kind"] == "sphere":
            require(
                dict(parts).get("pool", {}).get("divisor") == 2, "success disagreement"
            )
            expected.update(
                {
                    (ability.lower(), "save_ability"),
                    ("damage_roll", "amount"),
                    ("save_damage_shared", "distribution"),
                    ("save_damage_half", "success_policy"),
                }
            )
    r.links(owner, "uses_concept")
    links = [
        (e["object"], e.get("role"))
        for e in r.g.edges
        if e["subject"] == owner and e["predicate"] == "uses_concept"
    ]
    require(
        len(links) == len(expected) and set(links) == expected,
        "unconsumed or missing relationship",
    )
    require(not roles and not fields, "unconsumed owner terms")
    return link(parts), holds
