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


def collect(r, key):
    owners = r.links(key, "has_rule")
    compose.verify_owners(r.g, key, owners)
    m = {}
    refs = set()
    for owner in sorted(owners):
        n = r.node(owner)
        require(
            n.get("type") == "Rule"
            and n.keys() <= {"type", "id", "mechanics", "claim", "semantics"},
            "owner fields",
        )
        roles = r.field(owner, "semantics")
        require(
            roles.keys() == {"recipient", "area_fields"}
            and roles["recipient"] == "area",
            "role",
        )
        fields = r.mechanics(owner)
        require(
            sorted(fields) == roles["area_fields"]
            and fields
            and not m.keys() & fields.keys(),
            "incomplete area facts",
        )
        m.update(fields)
        uses = r.links(owner, "uses_concept")
        require(key in uses, "orphan")
        refs.update(uses)
    return m, refs - owners - {key}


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
        if "base_slot" in m:
            require(m.pop("base_slot") == level, "growth")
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
    else:
        require(False, "geometry")
    g["visible"] = m.pop("requires_visible_ground", False)
    require(type(g["visible"]) is bool, "visibility")
    return g


def passive(r, m, refs):
    out = {}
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
    if "obscurement" in m:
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
    bound = any(
        "occurrence" in g.nodes[o].get("semantics", {})
        for o in r.links(key, "has_rule")
    )
    m, refs = ({}, set()) if bound else collect(r, key)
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
    require(m.pop("range_feet", feet) == feet and "mechanics" not in root, "range")
    spec.update(
        feet=feet,
        recipient="area",
        duration=duration,
        concentration=duration["concentration"],
        activation=activation.project(r, key, units),
    )
    branch = (
        exposures.bind(r, key, spec["level"], geometry)
        if bound
        else single_exposure(r, m, refs, spec["level"])
    )
    spec["steps"] = [dict(op="linked_action", ports={"area": branch})]
    return dict(
        program=spec,
        proof=r.proof,
        edges=sorted(r.edges),
        sha256=digest(canonical(spec)),
    )


def single_exposure(r, m, refs, level):
    branch = dict(shape=geometry(m, level), passive=passive(r, m, refs))
    if "save" in m or "save_ability" in m:
        branch["save"] = exposure(r, m, refs)
    if "movement_damage" in m:
        branch["travel"] = travel(m)
    for name, requires in [
        ("persistent_terrain", "terrain"),
        ("restraining_zone", "speed_zero"),
        ("obscuring_zone", "obscured"),
        ("noxious_zone", "block"),
    ]:
        if name in m:
            require(
                m.pop(name) is True
                and (
                    requires in branch["passive"]
                    or requires in branch.get("save", {}).get("grant", {})
                ),
                "scope conflict",
            )
    require(
        not m and (branch["passive"] or "save" in branch or "travel" in branch),
        "unresolved area terms " + str(sorted(m)),
    )
    return branch
