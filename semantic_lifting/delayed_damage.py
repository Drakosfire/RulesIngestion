"""Two damage events with a single recipient deadline. Keep their rolls separate."""

import re

from semantic_lifting.damage import positive, scaling
from semantic_lifting.reviewed import require


def lower(r, key, e, *, attack):
    root, rule = r.node(key), r.node(e)
    data = r.mechanics(e)
    tier = positive(r.field(key, "level"))
    scale = r.single(key, "scales_damage_by")
    require(
        tier <= 9
        and root.get("kind") == "Spell"
        and root.get("duration") == "Instantaneous"
        and root.get("casting_time") == "Action"
        and root.get("components")
        and r.links(key, "has_rule") == {e, scale}
        and rule.get("fraction_scope") == "initial_only"
        and not r.links(key, "uses_concept", "duration_mode")
        and not r.links(key, "uses_concept", "area_consequence")
        and not r.links(key, "uses_concept", "target_selection"),
        "delayed ownership",
    )
    require(
        not r.links(e, "has_rule")
        and not r.links(e, "precedes")
        and not r.links(key, "uses_concept", "melee_spell_attack")
        and not (
            r.links(key, "deals_damage")
            if attack
            else r.links(key, "uses_concept", "attack_effect")
        ),
        "competing damage route",
    )
    roles = {
        "amount": "damage_roll",
        "later_amount": "damage_roll",
        "later_recipient": "creature",
        "turn_order": "initiative_order",
        "due_on": "turn",
        "slot_scaling": "spell_higher_slot_level",
    }
    fields = {
        "id",
        "claim",
        "type",
        "trigger",
        "mechanics",
        "growth_scope",
        "fraction_scope",
    }
    if attack:
        roles.update(
            resolution="attack_roll",
            critical_policy="critical_damage",
            ranged_spell_attack="glossary_spell_attack",
            miss_damage_rounding_context="fraction_round_down",
        )
        native = [key, "attack_roll", "turn"]
        fields.add("attack_count")
    else:
        roles.update(
            resolution="saving_throw",
            success_policy="save_damage_half",
            spell_area_shape="sphere",
            successful_save_rounding_context="fraction_round_down",
        )
        roles["save_ability"] = r.concept(e, "save_ability")
        native = [key, "saving_throw"]
        fields.update(
            {"recipients", "later_event", "range_feet", "radius_feet", "damage_type"}
        )
    links = [
        edge
        for edge in r.g.edges
        if edge["subject"] == e and edge["predicate"] == "uses_concept"
    ]
    require(
        rule.keys() == fields
        and len(links) == len(roles) + len(native)
        and sorted(x["object"] for x in links if "role" not in x) == sorted(native),
        "delayed terms",
    )
    r.links(e, "uses_concept")
    for role, target in roles.items():
        require(r.concept(e, role) == target, role)
    # 'turn' is a vocabulary reference. Timing comes from the supported
    # effect and order rule, never from a bare reference.
    require(
        "turn" in r.g.nodes
        and r.mechanics("initiative_order").get("persists_across_rounds") is True
        and r.mechanics("damage_roll") == {"minimum_damage": 0},
        "event policy",
    )
    r.node("creature")
    r.node(roles["resolution"])
    policy = r.mechanics(roles["slot_scaling"])
    if attack:
        dice = [k for k in data if re.fullmatch("initial_d[1-9][0-9]*", k)]
        require(
            len(dice) == 1
            and scale != e
            and rule["trigger"] == "hit"
            and rule["growth_scope"] == "both"
            and positive(rule["attack_count"]) == 1
            and data.get("attack") == "ranged_spell_attack"
            and data.get("later_event") == "end_target_next_turn"
            and r.node(scale).keys() == {"id", "claim", "type", "mechanics"}
            and r.links(scale, "uses_concept") == {key, "spell_higher_slot_level"},
            "delayed attack",
        )
        sides = positive(int(dice[0][9:]))
        up = r.mechanics(scale)
        require(
            data.keys()
            == {
                dice[0],
                f"later_d{sides}",
                "later_event",
                "attack",
                "range_feet",
                "miss_initial_divisor",
                "type",
            }
            and up.keys() == {"base_slot", f"additional_d{sides}_per_slot"},
            "attack quantities",
        )
        count = positive(data[dice[0]])
        later = positive(data[f"later_d{sides}"])
        growth = scaling(tier, up, policy, count, sides)
        future = growth.copy()
        kind = data["type"]
        distance = data["range_feet"]
        divisor = positive(data["miss_initial_divisor"])
        # The mixed locator identifies context. Use the supported general rule.
        require(r.field("glossary_round_down", "rounding") == "down", "rounding")
    else:
        require(
            scale == e
            and rule["trigger"] == "failed_save"
            and rule["growth_scope"] == "initial_only"
            and rule["later_event"] == "end_target_next_turn"
            and rule["recipients"] == "simultaneous"
            and data.keys()
            == {
                "base_slot_level",
                "initial_dice",
                "delayed_dice",
                "die_sides",
                "initial_extra_dice_per_level",
                "success_divisor",
            },
            "delayed area",
        )
        sides = positive(data["die_sides"])
        count = positive(data["initial_dice"])
        later = positive(data["delayed_dice"])
        growth = scaling(
            tier,
            {
                "base_slot": data["base_slot_level"],
                "extra_dice_per_slot": data["initial_extra_dice_per_level"],
            },
            policy,
            count,
            sides,
        )
        future = scaling(tier, {}, policy, later, sides, fixed=True)
        kind = rule["damage_type"]
        distance = rule["range_feet"]
        divisor = positive(data["success_divisor"])
        half = r.mechanics("save_damage_half")
        require(
            half.get("rounding") == "down"
            and half.get("requires_effect_permission") is True
            and half.get("divisor") == divisor
            and "fraction_round_down"
            in r.links("save_damage_half", "uses_concept", "context")
            and positive(rule["radius_feet"])
            and r.field(roles["save_ability"], "ability_label")
            == roles["save_ability"].capitalize(),
            "area policy",
        )
    require(
        type(distance) is int
        and distance > 0
        and root.get("range") == f"{distance} feet"
        and sides >= 2
        and divisor == 2
        and kind in [row[0] for row in r.field("glossary_damage_types_table", "rows")],
        "damage basis",
    )
    delayed = {
        "trigger": rule["trigger"],
        "when": (data if attack else rule)["later_event"],
        "base": later,
        "sides": sides,
        "growth": future,
        "damage_type": kind,
    }
    half = {"kind": "floor", "divisor": divisor}
    if attack:
        delayed["critical"] = "ask_damage_dice_scope"
        return {
            "count": 1,
            "dice": count,
            "sides": sides,
            "kind": kind,
            "growth": growth,
            "scale": "dice",
            "miss": half,
            "delayed": delayed,
        }
    return {
        "op": "save_damage",
        "resolution": roles["resolution"],
        "ability": roles["save_ability"],
        "damage_type": kind,
        "base": count,
        "sides": sides,
        "growth": growth,
        "scope": "simultaneous",
        "success": half,
        "delayed": delayed,
    }
