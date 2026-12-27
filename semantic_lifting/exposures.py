"""Link independently owned exposures. Stable step identity excludes source names."""

from semantic_lifting.compose import verify_owners
from semantic_lifting.damage import positive, pool, scaling
from semantic_lifting.outcomes import ABILITIES, take
from semantic_lifting.reviewed import canonical, digest, require

EVENTS = {
    "initial_inside": "initial",
    "first_entry_on_turn": "first_entry",
    "own_turn_ends_in_wall": "end",
    "starts_turn_inside": "start",
    "enters": "entry",
}


def schedule(m):
    raw = take(m, "events", "movement_triggers")
    require(
        isinstance(raw, list)
        and raw
        and all(isinstance(k, str) and k in EVENTS for k in raw),
        "event binding",
    )
    when = sorted(EVENTS[k] for k in raw)
    require(
        len(set(when)) == len(raw) and not {"entry", "first_entry"} <= set(when),
        "overlapping entry",
    )
    freq = take(m, "frequency")
    require(freq in ("per_event", "per_creature_turn"), "frequency")
    return dict(when=when, once=freq == "per_creature_turn")


def linked(r, owner, role, target):
    require(r.concept(owner, role) == target, role)
    r.node(target)


def exposure(r, owner, m, growth, level, passive):
    s = schedule(m)
    linked(r, owner, "amount", "damage_roll")
    count, sides = pool(
        dict(base_dice=take(m, "base_dice"), die_sides=take(m, "die_sides"))
    )
    kind = take(m, "damage_type")
    require(isinstance(kind, str) and kind.strip(), "damage type")
    curve = scaling(level, growth, r.mechanics("spell_higher_slot_level"), count, sides)
    s["pool"] = dict(count=count, sides=sides, kind=kind, growth=curve)
    if "save_ability" in m:
        linked(r, owner, "resolution", "saving_throw")
        linked(r, owner, "success_policy", "save_damage_half")
        half = r.mechanics("save_damage_half")
        require(
            half.get("rounding") == "down"
            and positive(take(m, "damage_divisor_on_success"))
            == half.get("divisor")
            == 2
            and "fraction_round_down" in r.links("save_damage_half", "uses_concept"),
            "success",
        )
        r.node("fraction_round_down")
        ability = take(m, "save_ability")
        require(ability in ABILITIES, "save")
        s.update(ability=ability, divisor=2)
        if "initial" in s["when"]:
            linked(r, owner, "distribution", "save_damage_shared")
            require(
                canonical(r.mechanics("save_damage_shared"))
                == canonical(
                    dict(min_targets=2, requires_simultaneous_saves=True, roll_count=1)
                ),
                "distribution",
            )
            s["shared"] = True
    else:
        require(
            take(m, "automatic") is True
            and not r.links(owner, "uses_concept", "resolution")
            and not r.links(owner, "uses_concept", "success_policy"),
            "automatic impact",
        )
    if "feet_per_foot" in m:
        require(
            "cost" not in passive
            and "movement_budget" in r.links(owner, "uses_concept"),
            "movement",
        )
        r.node("movement_budget")
        passive["cost"] = positive(m.pop("feet_per_foot"))
    if "damage_side_reach_ft" in m:
        require("end" in s["when"] and take(m, "choose_side") is True, "side scope")
        s["reach"] = positive(m.pop("damage_side_reach_ft"))
    require(not m, "unconsumed exposure " + str(sorted(m)))
    return s


def bind(r, key, level, geometry):
    owners = r.links(key, "has_rule")
    verify_owners(r.g, key, owners)
    effects = {}
    growth = {}
    shape = None
    passive = {}
    for o in sorted(owners):
        node = r.node(o)
        require(
            node.get("type") == "Rule"
            and node.keys() <= {"id", "type", "claim", "mechanics", "semantics"}
            and key in r.links(o, "uses_concept"),
            "owner",
        )
        roles = r.field(o, "semantics")
        require(
            roles.keys() == {"recipient", "occurrence", "area_fields"}
            and roles["recipient"] == "area",
            "unbound occurrence context",
        )
        m = dict(r.mechanics(o))
        require(roles["area_fields"] == sorted(m), "incomplete occurrence facts")
        if roles["occurrence"] == "boundary":
            require(shape is None, "duplicate shape")
            shape = geometry(m, level)
            require(
                shape["kind"] == "wall"
                and take(m, "solid_surface") is True
                and take(m, "blocks_sight") is True,
                "wall",
            )
            shape.update(
                solid=True,
                ring_height=positive(take(m, "ring_height_feet")),
                fixed_diameter=take(m, "fixed_ring_diameter"),
                variable_height=take(m, "variable_ring_height"),
            )
            require(
                all(
                    type(shape[f]) is bool
                    for f in ("fixed_diameter", "variable_height")
                )
                and not m,
                "shape facts",
            )
            passive["blocks_sight"] = True
        else:
            require(roles["occurrence"] == "exposure", "unknown occurrence")
            effects[o] = m
            if "base_slot_level" in m:
                linked(r, o, "scaling", "spell_higher_slot_level")
                growth[o] = dict(
                    base_slot=m.pop("base_slot_level"),
                    extra_dice_per_slot=take(m, "dice_per_extra_level"),
                )
    require(shape and effects, "empty subscriptions")
    steps = {}
    for o, m in effects.items():
        provider = o if o in growth else r.concept(o, "growth_provider")
        require(
            provider in growth
            and not (o in growth and r.links(o, "uses_concept", "growth_provider")),
            "ambiguous growth",
        )
        s = exposure(r, o, m, growth[provider], level, passive)
        step = digest(canonical(s))
        require(step not in steps, "duplicate exposure")
        steps[step] = s
    return dict(shape=shape, passive=passive, subscriptions=steps)
