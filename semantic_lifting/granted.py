"""Actor, activation, origin and resolution are independently bound terms."""

import re
from semantic_lifting import attacks
from semantic_lifting.damage import positive
from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import critical, dice, take


def limit(r, o):
    require(
        r.mechanics(r.concept(o, "activation_limit")).get("max_per_own_turn") == 1,
        "action limit",
    )


def area(r, p, m, o):
    origin = {}
    if "cone_feet" in m:
        require(
            take(m, "requires_willing") is True
            and take(m, "requires_touch") is True
            and p["feet"] is None,
            "willing touch",
        )
        require(
            take(m, "grant_breath_action") is True
            and take(m, "action_actor") == "recipient",
            "recipient entitlement",
        )
        require(r.concept(o["cone_feet"], "area_shape") == "glossary_cone", "shape")
        r.node("glossary_cone")
        origin = dict(
            actor="recipient",
            kind="cone",
            size=positive(take(m, "cone_feet")),
            initial=False,
        )
        kinds = take(m, "damage_types")
        require(
            isinstance(kinds, list)
            and kinds
            and all(isinstance(k, str) and k for k in kinds),
            "damage choices",
        )
        origin["choices"] = sorted(kinds)
        m["type"] = "choice"
        action = take(m, "action")
    else:
        root = o.get("origin_radius_feet")
        require(
            root
            and r.concept(root, "strike_below_cloud") == o.get("impact_radius_feet")
            and r.concept(root, "area_shape") == "glossary_cylinder",
            "origin and impact",
        )
        r.node("glossary_cylinder")
        require(
            take(m, "above_caster") is True
            and take(m, "visible_origin") is True
            and take(m, "requires_visible_point_under_cloud") is True
            and take(m, "repeat_strike") is True
            and take(m, "on_creation") is True,
            "strike visibility",
        )
        require(
            take(m, "range_feet") == p["feet"]
            and take(m, "requires_outdoors_and_storm_at_cast") is True
            and r.concept(o["save"], "conditional_storm_damage") == o.get("extra_d10"),
            "environment",
        )
        origin = dict(
            actor="caster",
            kind="point",
            size=positive(take(m, "impact_radius_feet")),
            initial=True,
            radius=positive(take(m, "origin_radius_feet")),
            height=positive(take(m, "height_feet")),
            storm=positive(take(m, "extra_d10")),
        )
        action = take(m, "repeat_action")
    require(
        action == "Magic"
        and {"magic_action", "saving_throw", "fraction_round_down"}
        <= r.links(o["save"], "uses_concept"),
        "action and save policies",
    )
    for concept in ("magic_action", "saving_throw", "fraction_round_down"):
        r.node(concept)
    require(take(m, "success_divisor") == 2, "save divisor")
    return dict(action=action, save=take(m, "save"), pool=dice(m, p["level"]), **origin)


def mobile(r, p, m, o):
    limit(r, o["later_cost"])
    require(
        take(m, "later_cost") == "Bonus Action"
        and take(m, "attack") == "melee_spell_attack"
        and take(m, "adds_modifier") is True,
        "attack grant",
    )
    _, natural, crit = attacks.procedure(
        r, r.concept(o["attack"], "melee_spell_attack")
    )
    if "damage_d12" in m:
        require("base_d12" not in m, "competing pool")
        m["base_d12"] = m.pop("damage_d12")
    if m.pop("movable_sword", False):
        require(
            take(m, "creation_range_feet") == p["feet"]
            and take(m, "on_creation") is True
            and take(m, "destination_visible") is True,
            "placement",
        )
        visible, optional = True, False
    else:
        require(
            take(m, "repeat_attack") is True
            and take(m, "optional_initial") is True
            and take(m, "creature_required") is True,
            "attack subject",
        )
        visible, optional = False, True
    return dict(
        kind="attack",
        action="Bonus Action",
        actor="caster",
        visible=visible,
        optional=optional,
        initial=True,
        reach=positive(take(m, "attack_distance_feet")),
        move=positive(take(m, "move_feet")),
        pool=dice(m, p["level"]),
        natural=natural,
        critical=crit["dice_rolls_each"],
    )


def mark(r, p, m, o):
    limit(r, o["prior_target_dropped_to_hp"])
    require(
        take(m, "prior_target_dropped_to_hp") == 0
        and take(m, "action", "transfer_action") == "Bonus Action"
        and take(m, "visible_creature") is True
        and take(m, "range_feet") == p["feet"],
        "transfer gate",
    )
    tiers = take(m, "hours_by_minimum_slot", "hour_limits_by_minimum_slot")
    require(
        isinstance(tiers, dict)
        and tiers.get(str(p["level"])) == 1
        and m.pop("base_slot", p["level"]) == p["level"],
        "lifetime base",
    )
    require(
        all(
            str(i) in set("123456789") and type(h) is int and 1 <= h <= 24
            for i, h in tiers.items()
        ),
        "lifetime tiers",
    )
    require(p["duration"]["rounds"] == 600, "hour")
    action = dict(kind="mark", action="Bonus Action", actor="caster", tiers=tiers)
    match = re.fullmatch(r"([1-9]\d*)d([1-9]\d*) ([A-Za-z]+)", take(m, "hit_damage"))
    require(match, "damage expression")
    n, sides, kind = match.groups()
    if "ability_choice" in m:
        require(
            take(m, "ability_choice") is True
            and take(m, "affected_roll") == "ability_check"
            and take(m, "modifier") == "Disadvantage"
            and take(m, "curse_rider") is True
            and take(m, "requires_later_turn") is True,
            "ability scope",
        )
        action.update(ability=True, later=True)
    else:
        require(
            take(m, "mark_rider") is True
            and take(m, "finding_check_modifier") == "Advantage"
            and take(m, "finding_check_requires_current_mark") is True
            and take(m, "visible_replacement") is True,
            "tracking scope",
        )
        action.update(finding=take(m, "finding_checks"))
    return dict(
        granted=action,
        hit=dict(
            when="attack",
            attacks=["weapon", "melee_weapon", "unarmed", "spell"],
            critical=critical(r, o["hit_damage"]),
            pool=dict(kind=kind, count=int(n), sides=int(sides)),
        ),
    )


def project(r, p, root, m, o):
    require(
        p.get("duration") and p["concentration"] and not root.get("mechanics"),
        "grant lifetime or header",
    )
    distance = root["range"]
    require(
        distance == "Touch" or re.fullmatch(r"[1-9]\d* feet", distance), "grant range"
    )
    p["feet"] = None if distance == "Touch" else int(distance.split()[0])
    if "GP" in root["components"]:
        # Historical claims without a priced-material relationship stay held.
        owner = o.get("component_gp")
        require(owner, "missing component_gp")
        require(
            owner and r.links(owner, "uses_concept", "price_policy"), "invalid quantity"
        )
        from semantic_lifting.illumination import price

        gp = price(r, owner, take(m, "component_gp"))
        require(
            f"{gp}+ GP" in root["components"]
            and "consume" not in root["components"]
            and r.mechanics("spell_component_material")[
                "consumed_only_if_description_says"
            ],
            "material",
        )
        p["equipment"] = gp
    if "prior_target_dropped_to_hp" in m:
        return mark(r, p, m, o)
    if "later_cost" in m:
        return dict(granted=mobile(r, p, m, o))
    require(
        "save" in o and ("cone_feet" in m or "repeat_strike" in m), "grant operation"
    )
    return dict(granted=area(r, p, m, o))
