"""Link independently owned exposures. Stable step identity excludes source names."""

from semantic_lifting.damage import positive, pool, scaling
from semantic_lifting.outcomes import ABILITIES, take
from semantic_lifting.reviewed import canonical, require

EVENTS = {
    "area_enters_space": "crossing",
    "initial_inside": "initial",
    "first_entry_on_turn": "first_entry",
    "own_turn_ends_in_wall": "end",
    "starts_turn_inside": "start",
    "enters": "entry",
    "appears_around": "initial",
    "first_entry": "first_entry",
    "ends_own_turn_inside": "end",
    "ends_turn_inside": "end",
}


def schedule(m):
    raw = take(m, "events", "movement_triggers", "save_triggers")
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
    if "maximum_saves_per_turn" in m:
        require(
            positive(m.pop("maximum_saves_per_turn")) == 1 and "frequency" not in m,
            "limit",
        )
        freq = "per_creature_turn"
    else:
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
    if growth is None:
        require(
            take(m, "fixed_damage") is True
            and not r.links(owner, "uses_concept", "scaling"),
            "fixed",
        )
        curve = dict(basis="fixed", base=level)
    else:
        curve = scaling(
            level, growth, r.mechanics("spell_higher_slot_level"), count, sides
        )
    s["pool"] = dict(count=count, sides=sides, kind=kind, growth=curve)
    if "save_ability" in m or "save" in m:
        linked(r, owner, "resolution", "saving_throw")
        linked(r, owner, "success_policy", "save_damage_half")
        half = r.mechanics("save_damage_half")
        require(
            half.get("rounding") == "down"
            and positive(take(m, "damage_divisor_on_success", "success_divisor"))
            == half.get("divisor")
            == 2
            and "fraction_round_down" in r.links("save_damage_half", "uses_concept"),
            "success",
        )
        r.node("fraction_round_down")
        ability = take(m, "save_ability", "save")
        require(ability in ABILITIES, "save")
        s.update(ability=ability, divisor=2)
        if {"initial", "crossing"}.intersection(s["when"]):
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
    if "damage_side_reach_ft" in m:
        require("end" in s["when"] and take(m, "choose_side") is True, "side scope")
        s["reach"] = positive(m.pop("damage_side_reach_ft"))
    require(not m, "unconsumed exposure " + str(sorted(m)))
    return s
