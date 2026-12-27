"""Close native area claims against their owners, triggers and shared definitions."""

import re
from semantic_lifting import activation, compose, exposures
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage
from semantic_lifting.reviewed import canonical, digest, require


def number(value):
    require(type(value) is int and 0 < value <= 10000, "extent")
    return value


def take(m, *keys):
    matches = [m.pop(k) for k in keys if k in m]
    require(len(matches) == 1, "missing or ambiguous " + str(keys))
    return matches[0]


def geometry(m, level):
    kind = m.pop("shape", None)
    g = dict(kind=kind)
    if kind == "square":
        g["side"] = number(
            take(m, "side_feet", "square_feet_per_side", "square_side_feet")
        )
    elif kind in ("sphere", "cylinder"):
        g["radius"] = number(take(m, "radius_feet", "base_radius_feet"))
        if kind == "cylinder":
            g["height"] = number(m.pop("height_feet", None))
        if "extra_radius_per_slot_feet" in m:
            require(number(m.pop("base_slot", None)) == level, "growth")
            g["extra"] = number(m.pop("extra_radius_per_slot_feet", None))
    elif kind == "wall":
        require(m.pop("create_wall", None) is True, "wall")
        for dim in (
            "max_ring_diameter_feet",
            "max_straight_length_feet",
            "height_feet",
            "thickness_feet",
        ):
            g[dim] = number(m.pop(dim, None))
        if "solid_surface" in m:
            require(m.pop("solid_surface") is True, "support")
            g.update(
                solid=True,
                ring_height=number(take(m, "ring_height_feet")),
                fixed_diameter=take(m, "fixed_ring_diameter"),
                variable_height=take(m, "variable_ring_height"),
            )
            require(
                all(type(g[f]) is bool for f in ("fixed_diameter", "variable_height")),
                "wall limits",
            )
    else:
        require(False, "geometry")
    g["visible"] = m.pop("requires_visible_ground", False)
    require(type(g["visible"]) is bool, "visibility")
    return g


def check_policy(r, owner):
    policy = r.concept(owner, "check_policy")
    context = r.links(policy, "uses_concept", "context")
    rule = r.mechanics(policy)
    require(
        context == {"wisdom", "skill_perception", "lightly_obscured", "disadvantage"}
        and rule
        == dict(
            check="Wisdom (Perception)",
            relies_on="sight",
            obscurement="Lightly Obscured",
            penalty="Disadvantage",
        ),
        "unsupported check policy",
    )
    require(
        r.concept("skill_perception", "typical_ability") == "wisdom", "check ability"
    )
    for k in ("skill_perception", "lightly_obscured", "disadvantage"):
        r.node(k)
    return dict(
        check=rule["check"], requires=rule["relies_on"], mode=rule["penalty"].lower()
    )


def passive(r, m, refs, owner=None):
    out = {}
    if "properties" in m:
        properties = m.pop("properties")
        require(type(properties) is list and properties, "properties")
        for value in properties:
            term = (
                {
                    "Lightly Obscured": "obscurement",
                    "Heavily Obscured": "obscurement",
                    "Difficult Terrain": "terrain",
                }.get(value)
                if isinstance(value, str)
                else None
            )
            require(term and term not in m, "duplicate or unknown property")
            m[term] = value
    if "blocks_sight" in m:
        require(m.pop("blocks_sight") is True, "sight")
        out["blocks_sight"] = True
    if "feet_per_foot" in m:
        require("movement_budget" in refs, "movement")
        r.node("movement_budget")
        out["cost"] = number(m.pop("feet_per_foot"))
    if "ground_effect" in m or "terrain" in m:
        require(
            take(m, "ground_effect", "terrain") == "Difficult Terrain"
            and "difficult_terrain" in refs,
            "terrain",
        )
        term = "glossary_difficult_terrain_examples"
        require(
            "difficult_terrain" in r.links(term, "uses_concept"), "terrain definition"
        )
        out["terrain"] = number(r.mechanics(term).get("extra_foot_per_foot"))
    if "flammable" in m:
        require(m.pop("flammable") is False, "ignition")
        out["flammable"] = False
    if owner and r.links(owner, "uses_concept", "check_policy"):
        require(m.get("obscurement") == "Lightly Obscured", "unbound check policy")
    if m.get("obscurement") == "Lightly Obscured":
        require("lightly_obscured" in refs and owner, "light policy")
        m.pop("obscurement")
        out["check_modifier"] = check_policy(r, owner)
    elif "obscurement" in m:
        require(
            m.pop("obscurement") == "Heavily Obscured"
            and refs & {"heavily_obscured", "glossary_heavily_obscured"},
            "obscurement",
        )
        r.node("glossary_heavily_obscured")
        require(
            "blinded" in r.links("glossary_heavily_obscured", "uses_concept")
            and r.field("glossary_blinded_effect", "cannot_see") is True
            and set(r.mechanics("glossary_blinded_effect")["attack_roll_modifiers"])
            == {"outgoing_disadvantage", "incoming_advantage"},
            "sight",
        )
        out["obscured"] = True
    if "cover" in m:
        require(
            m.pop("cover") == "Three-Quarters Cover"
            and "three_quarters_cover" in refs
            and r.mechanics("cover_no_stack").get("policy") == "strongest_applicable",
            "cover",
        )
        c = r.mechanics("three_quarters_cover_benefit")
        out["cover"] = {k: number(c.get(k)) for k in ("ac_bonus", "dex_save_bonus")}
    if "suppress_sound" in m:
        require(
            m.pop("suppress_sound") is True
            and m.pop("deafened_scope", None)
            == m.pop("thunder_immunity_scope", None)
            == "entirely_inside"
            and {"glossary_deafened", "damage_type_immunity"} <= refs
            and r.mechanics("damage_type_immunity").get("damage_taken") == 0
            and "magical_silence"
            in r.mechanics("spell_component_verbal").get("blocked_by", [])
            and r.field(
                r.concept("glossary_deafened", "condition_definition"), "cannot_hear"
            )
            is True,
            "sound",
        )
        out.update(silence=True, immune="Thunder")
    for k in ("strong_wind_disperses", "douse_flames"):
        if k in m:
            require(m.pop(k) is True, "environment")
            out[k] = True
    return out


def grant(r, m, refs):
    label = take(
        m, "condition_on_failure", "failure_condition", "failed_condition", "condition"
    )
    g = dict(label=label, until=m.pop("impairment_ends", None))
    if label == "Prone":
        require("prone" in refs and g["until"] == "stand", "posture")
        definition = r.mechanics(r.single("prone", "has_rule"))
        g.update(
            near=number(definition.get("close_distance_ft")),
            stand=number(definition.get("righting_divisor")),
            crawl=number(r.mechanics("glossary_crawling_cost").get("extra_feet")),
        )
        require(
            definition.get("requires_speed") is True
            and definition.get("outgoing_disadvantage") is True,
            "prone definition",
        )
    elif label == "Restrained":
        require(
            "glossary_restrained" in refs and g["until"] == "spell_end", "restraint"
        )
        d = r.mechanics(r.concept("glossary_restrained", "condition_definition"))
        require(
            d.get("speed_zero") is True
            and d.get("disadvantage_saves") == ["Dexterity"]
            and set(d.get("attack_roll_modifiers", []))
            == {"incoming_advantage", "outgoing_disadvantage"},
            "restraint definition",
        )
        g["speed_zero"] = True
        if "check" in m:
            require(
                m.pop("action_required", None) is True
                and m.pop("check") == "Strength (Athletics)"
                and m.pop("dc_source", None) == "spell_save_dc"
                and {"spell_save_dc", "skill_athletics", "action_general"} <= refs,
                "escape",
            )
            g["escape"] = "Strength (Athletics)"
    elif label == "Poisoned":
        require(
            "glossary_poisoned" in refs and g["until"] == "end_of_current_turn",
            "temporary condition",
        )
        d = r.mechanics(r.concept("glossary_poisoned", "condition_definition"))
        require(
            d.get("ability_check_modifiers") == ["disadvantage"]
            and d.get("attack_roll_modifiers") == ["outgoing_disadvantage"],
            "condition effects",
        )
        g["block"] = m.pop("blocked_actions", [])
        require(set(g["block"]) <= {"Action", "Bonus Action"}, "action restrictions")
    else:
        require(False, "condition definition")
    return g


EVENTS = {
    "initial_inside": "initial",
    "appears_under_standing_creature": "standing",
    "enters": "entry",
    "first_entry_on_turn": "first_entry",
    "ends_own_turn_inside": "end",
    "ends_turn_inside": "end",
    "starts_turn_inside": "start",
    "starts_turn_in_zone": "start",
}


def exposure(r, m, refs):
    raw = take(m, "events", "triggers", "save_triggers")
    require(
        type(raw) is list
        and raw
        and set(raw) <= EVENTS.keys()
        and len(raw) == len(set(raw)),
        "event scope",
    )
    ability = take(m, "save", "save_ability").title()
    require(
        ability
        in {
            "Strength",
            "Dexterity",
            "Constitution",
            "Wisdom",
            "Charisma",
            "Intelligence",
        }
        and "saving_throw" in refs,
        "save",
    )
    s = dict(when=sorted(EVENTS[x] for x in raw), ability=ability)
    if "maximum_saves_per_creature_per_turn" in m:
        require(number(m.pop("maximum_saves_per_creature_per_turn")) == 1, "save limit")
        s["once"] = True
    if "exclude_caster" in m:
        require(m.pop("exclude_caster") is True, "selection")
        s["exclude_caster"] = True
    if "failed_damage" in m:
        match = re.fullmatch(
            r"([1-9]\d*)d([1-9]\d*) ([A-Za-z]+)", m.pop("failed_damage")
        )
        require(match, "damage pool")
        s["pool"] = dict(
            count=number(int(match[1])), sides=number(int(match[2])), kind=match[3]
        )
        if "success_divisor" in m:
            require(
                "fraction_round_down" in refs and m.pop("success_divisor") == 2,
                "fraction",
            )
            s["pool"]["divisor"] = 2
    if m.keys() & {
        "condition_on_failure",
        "failure_condition",
        "failed_condition",
        "condition",
    }:
        s["grant"] = grant(r, m, refs)
    if "failure_ends_concentration" in m:
        require(
            m.pop("failure_ends_concentration") is True and "concentration" in refs,
            "focus",
        )
        s["break_focus"] = True
    if "truth_constraint" in m:
        require(
            m.pop("truth_constraint") is True
            and m.pop("allows_evasion_or_silence", None) is True
            and m.pop("caster_knows_result", None) is True,
            "speech",
        )
        s["truth"] = True
    require(s.keys() & {"grant", "pool", "truth", "break_focus"}, "empty save")
    return s


def travel(m):
    require(
        m.pop("movement_damage") is True
        and m.pop("action", None) == "Search"
        and m.pop("ability", None) == "Wisdom"
        and m.pop("skills", None) == ["Perception", "Survival"]
        and m.pop("camouflaged", None) is True,
        "hazard detection",
    )
    damage = m.pop("damage_type", None)
    require(isinstance(damage, str) and damage, "movement damage")
    return dict(
        feet=number(m.pop("feet_per_increment", None)),
        kind=damage,
        count=number(m.pop("dice_per_increment", None)),
        sides=number(m.pop("die_sides", None)),
    )


def lower(g, key, units, *, components_only=False):
    r = Damage(g, {})
    spec, _ = casting_terms(r, key)
    root = r.node(key)
    duration = compose.lifetime(r, key, root, units)
    require(
        duration
        and duration["concentration"]
        == ("concentration" in r.links(key, "uses_concept")),
        "area duration",
    )
    distance = root["range"]
    require(
        re.fullmatch(r"[1-9]\d* feet", distance)
        and "GP" not in root["components"].upper(),
        "origin",
    )
    feet = int(distance.split()[0])
    require("mechanics" not in root, "range")
    spec.update(
        feet=feet,
        recipient="area",
        duration=duration,
        concentration=duration["concentration"],
        activation=activation.project(r, key, units),
    )
    branch = assemble(r, key, spec["level"], feet)
    spec["steps"] = [dict(op="linked_action", ports={"area": branch})]
    return dict(
        program=spec,
        proof=r.proof,
        edges=sorted(r.edges),
        sha256=digest(canonical(spec)),
    )


# A source can contribute to multiple components. Only intrinsic subclauses
# (an escape check or a search action) are joined to another owner's fields.
MARKERS = {
    "persistent_terrain": "terrain",
    "restraining_zone": "speed_zero",
    "obscuring_zone": "obscured",
    "noxious_zone": "block",
    "persistent_zone": "subscriptions",
}


def owners(r, key):
    ids = r.links(key, "has_rule")
    compose.verify_owners(r.g, key, ids)
    for o in sorted(ids):
        node = r.node(o)
        require(
            node.get("type") == "Rule"
            and node.keys() <= {"id", "type", "claim", "mechanics", "semantics"},
            "owner fields",
        )
        m = dict(r.mechanics(o))
        roles = dict(r.field(o, "semantics"))
        require(
            m and roles.pop("area_fields", None) == sorted(m), "incomplete area facts"
        )
        kind = roles.pop("occurrence", None)
        require(
            kind in (None, "boundary", "continuous", "exposure", "movement"),
            "unknown occurrence",
        )
        if roles == {"delivery": "sphere"}:
            require(kind == "exposure", "delivery")
        else:
            require(
                roles == {"recipient": "area"}
                or (
                    kind in ("boundary", "movement")
                    and roles == {"audience": "recipient"}
                ),
                "area roles",
            )
        refs = r.links(o, "uses_concept")
        require(key in refs, "orphan")
        yield o, kind, roles, m, refs - ids - {key}


def movement(r, owner, m):
    require(
        set(m) == {"event", "direction", "choice", "feet"}
        and m["event"] == "caster_turn_start"
        and m["direction"] == "away_from_caster"
        and type(m["choice"]) is bool,
        "movement instruction",
    )
    exposures.linked(r, owner, "range_policy", "spell_range_movable")
    require(
        canonical(r.mechanics("spell_range_movable"))
        == canonical(
            dict(description_can_override=True, later_range_restricted_by_default=False)
        ),
        "movable range",
    )
    return dict(
        when=m["event"],
        feet=number(m["feet"]),
        direction=m["direction"],
        choice=m["choice"],
        range_at_placement_only=True,
    )


def assemble(r, key, level, feet):
    branch = {"passive": {}}
    markers = set()
    effects = {}
    growth = {}
    deliveries = {}
    motion = None
    crossing = False
    # Existing save and travel ports each have at most one producer.
    save, search, travel_terms, escape = {}, {}, {}, {}
    save_refs = set()
    for o, kind, roles, m, refs in owners(r, key):
        if kind == "movement":
            require(motion is None, "duplicate motion")
            motion = o
            branch["motion"] = movement(r, o, m)
            continue
        if "delivery" in roles:
            deliveries[o] = roles["delivery"]
        if "range_feet" in m:
            require(number(m.pop("range_feet")) == feet, "range")
        for marker in m.keys() & MARKERS.keys():
            require(marker not in markers and m.pop(marker) is True, "scope")
            markers.add(marker)
        if "shape" in m:
            require(
                kind in (None, "boundary") and "shape" not in branch, "duplicate shape"
            )
            boundary = o
            branch["shape"] = geometry(m, level)
            if "audience" in roles:
                require(branch["shape"]["kind"] in refs, "unlinked geometry")
        else:
            require(kind != "boundary", "missing boundary")
        contributions = passive(r, m, refs, o)
        require(
            not branch["passive"].keys() & contributions.keys(),
            "duplicate contribution",
        )
        branch["passive"].update(contributions)
        if kind == "exposure":
            require(m, "empty exposure")
            effects[o] = m
            if {"base_slot", "base_slot_level"} & m.keys():
                exposures.linked(r, o, "scaling", "spell_higher_slot_level")
                growth[o] = dict(
                    base_slot=take(m, "base_slot", "base_slot_level"),
                    extra_dice_per_slot=take(
                        m, "dice_per_extra_level", "extra_dice_per_slot"
                    ),
                )
        elif kind:
            require(
                not m and (kind != "continuous" or contributions),
                "unconsumed area role",
            )
        elif "save" in m or "save_ability" in m:
            require(not save, "multiple condition saves")
            save = m
            save_refs.update(refs)
        elif "movement_damage" in m:
            require(not travel_terms, "duplicate movement")
            travel_terms = m
        elif "check" in m:
            require(
                not escape and set(m) == {"action_required", "check", "dc_source"},
                "escape owner",
            )
            escape = m
            save_refs.update(refs)
        elif "camouflaged" in m:
            require(
                not search and set(m) == {"action", "ability", "camouflaged", "skills"},
                "search owner",
            )
            search = m
        else:
            require(not m, "unresolved area terms " + str(sorted(m)))
    require(
        "shape" in branch and set(deliveries.values()) <= {branch["shape"]["kind"]},
        "area shape or delivery",
    )
    require(deliveries.keys() <= r.links(boundary, "uses_concept"), "unlinked delivery")
    if motion or r.links(boundary, "uses_concept", "motion_provider"):
        require(
            motion and r.concept(boundary, "motion_provider") == motion, "source motion"
        )
    if save or escape:
        require(save and not save.keys() & escape.keys(), "orphan or duplicate escape")
        fields = save | escape
        branch["save"] = exposure(r, fields, save_refs)
        require(not fields, "unconsumed save")
    if travel_terms or search:
        require(
            travel_terms and not travel_terms.keys() & search.keys(),
            "orphan or duplicate search",
        )
        fields = travel_terms | search
        branch["travel"] = travel(fields)
        require(not fields, "unconsumed movement")
    for o, m in effects.items():
        provider = r.links(o, "uses_concept", "growth_provider")
        fixed = "fixed_damage" in m
        require(
            not (provider and (o in growth or fixed)) and not (fixed and o in growth),
            "ambiguous growth",
        )
        source = r.concept(o, "growth_provider") if provider else o
        require(fixed or source in growth, "missing growth policy")
        moving = m.pop("source_moves", None)
        step = exposures.exposure(r, o, m, growth.get(source), level, branch["passive"])
        if "crossing" in step["when"]:
            require(
                motion
                and moving is True
                and r.concept(o, "crossing_source") == motion
                and step.get("shared")
                and step["once"],
                "unbound crossing",
            )
            crossing = True
        else:
            require(
                moving is None and not r.links(o, "uses_concept", "crossing_source"),
                "unexpected movement",
            )
        require("reach" not in step or branch["shape"]["kind"] == "wall", "side scope")
        identity = digest(canonical(step))
        steps = branch.setdefault("subscriptions", {})
        require(identity not in steps, "duplicate exposure")
        steps[identity] = step
    require((motion is not None) == crossing, "missing crossing")
    for name in markers:
        term = MARKERS[name]
        require(
            term in branch["passive"]
            or term in branch.get("save", {}).get("grant", {})
            or term in branch,
            "scope conflict",
        )
    require(branch["passive"] or branch.keys() - {"shape", "passive"}, "empty area")
    return branch
