"""Project light, observation, and suppression independently from delivery."""

import re
from semantic_lifting import attacks, granted
from semantic_lifting.areas import number
from semantic_lifting.subscriptions import take, hits
from semantic_lifting.reviewed import require


def price(r, owner, value):
    policy = r.mechanics(r.concept(owner, "price_policy"))
    require(
        policy.get("consumed_only_if_description_says") is True
        and type(value) is int
        and value > 0,
        "material price",
    )
    return value


def bands(r, m, o):
    light = {"bright": 0, "dim": 0}
    for keys, role, concept, band in [
        (
            ("bright_feet", "bright_radius_feet"),
            "inner_brightness",
            "bright_light",
            "bright",
        ),
        (
            ("additional_dim_feet", "dim_light_feet"),
            "outer_brightness",
            "dim_light",
            "dim",
        ),
    ]:
        for k in keys:
            if k in m:
                require(r.concept(o[k], role) == concept, "light definition")
                r.node(concept)
                light[band] = number(take(m, *keys))
                break
    return light


def suppress(r, m, o):
    owner = o["blocks_invisible_benefits"]
    require(
        take(m, "blocks_invisible_benefits", "suppress_invisible_benefits") is True
        and "glossary_invisible" in r.links(owner, "uses_concept"),
        "suppression",
    )
    label = r.concept(owner, "suppressed_benefits")
    definition = r.field(label, "semantics")
    require(
        definition["condition"] == "glossary_invisible"
        and definition["exception"] == "observer_sees"
        and r.mechanics(label)["initiative_roll_modifier"] == "advantage",
        "invisible definition",
    )
    return definition["condition"]


def overlap(m):
    radius = number(take(m, "sphere_radius_feet", "emanation_radius_feet"))
    require(
        take(m, "sphere_shape") == "Sphere"
        and take(m, "emanation_shape") == "Emanation"
        and take(m, "opaque_cover_blocks") is True
        and take(m, "requires_free_object") is True,
        "alternative source",
    )
    kinds = sorted(take(m, "kinds"))
    origin = take(m, "source")
    if origin == "Darkness":
        require(
            take(m, "darkvision_sees_through") is False
            and take(m, "nonmagical_light_illuminates") is False
            and take(m, "magical_darkness") is True
            and kinds == ["Bright Light", "Dim Light"],
            "darkness",
        )
    else:
        require(
            origin == "sunlight"
            and take(m, "dispel_darkness") is True
            and kinds == ["Darkness"],
            "sunlight",
        )
    return dict(
        origin="zone",
        emission=origin,
        radius=radius,
        dispel=kinds,
        max_level=number(take(m, "maximum_spell_level")),
    )


def hurl(r, m, o):
    require(
        take(m, "requires") == "Magic"
        and take(m, "allowed_subjects") == ["creature", "object"]
        and take(m, "later_hurl") is True,
        "attack targets",
    )
    owner = o["later_hurl"]
    require("magic_action" in r.links(owner, "uses_concept"), "action entitlement")
    _, natural, critical = attacks.procedure(r, r.concept(owner, "attack_procedure"))
    tiers = take(m, "dice_by_level")
    require(
        tiers.get("1") == 1
        and all(
            str(k).isdigit() and 1 <= int(k) <= 20 and number(v)
            for k, v in tiers.items()
        ),
        "tier coverage",
    )
    return dict(
        kind="ranged",
        action="Magic",
        actor="caster",
        reach=number(take(m, "range_feet")),
        natural=natural,
        critical=critical["dice_rolls_each"],
        pool=dict(
            kind=take(m, "damage_type"), sides=number(take(m, "die_sides")), tiers=tiers
        ),
    )


def project(r, p, root, m, o):
    terms = {}
    if "component_gp" in m or ("later_cost" in m and "attack" in m):
        return granted.project(r, p, root, m, o)
    require(
        p.get("duration") and not root.get("mechanics"), "emission duration or header"
    )
    light = bands(r, m, o)
    if "sphere_shape" in m:
        light.update(overlap(m))
        require(
            light["emission"] == "Darkness" or light["bright"] == light["radius"],
            "zone bands",
        )
    elif "cube_feet" in m and "objects_automatic" in m:
        require(
            take(m, "range_feet") == int(root["range"].split()[0])
            and take(m, "base_slot") == p["level"]
            and take(m, "objects_automatic") is True
            and take(m, "visible_target_attack_modifier") == "Advantage",
            "outline",
        )
        require(
            {"glossary_cube", "saving_throw"} <= r.links(o["save"], "uses_concept"),
            "area save",
        )
        light.update(
            origin="outline",
            size=number(take(m, "cube_feet")),
            ability=take(m, "save"),
            colors=take(m, "colors"),
            suppress=suppress(r, m, o),
            advantage="visible",
        )
    elif "illuminate_target" in m:
        require(
            take(m, "illuminate_target") is True
            and take(m, "attack_modifier") == "Advantage",
            "incoming modifier",
        )
        light.update(origin="target", suppress=suppress(r, m, o), advantage="always")
        terms.update(hits(r, p, root, m, o))
    elif "later_hurl" in m:
        require(
            root["range"] == "Self"
            and take(m, "requires_hand") is True
            and take(m, "held_emits_heat") is False
            and take(m, "held_ignites_objects") is False,
            "hand source",
        )
        light.update(
            origin="hand",
            heat=False,
            ignites=False,
            recast=take(m, "caster_recast_ends"),
        )
        terms["granted"] = hurl(r, m, o)
    elif root["range"] == "Touch" and "emit_light" in m:
        require(
            take(m, "exclude_other_carrier") is True
            and take(m, "opaque_cover_blocks") is True
            and take(m, "emit_light") is True
            and take(m, "color_choice") is True,
            "object restrictions",
        )
        light.update(
            origin="object",
            sizes=take(m, "allowed_sizes"),
            recast=take(m, "caster_recast_ends"),
        )
    elif root["range"] == "Touch" and "persistent_flame" in m:
        require(
            take(m, "persistent_flame") is True
            and take(m, "target") == "touched_object"
            and take(m, "can_be_hidden") is True
            and p["duration"].get("until_dispelled"),
            "flame source",
        )
        gp = price(r, o["consume_gp"], take(m, "consume_gp"))
        require(
            f"{gp}+ GP" in root["components"] and "consumes" in root["components"],
            "component",
        )
        p["material"] = dict(consume=True, minimum_gp=gp)
        light.update(
            origin="object",
            heat=take(m, "heat"),
            fuel=take(m, "fuel_consumed"),
            quench=take(m, "can_be_quenched"),
        )
    else:
        require(False, "unbound emission or visibility")
    require(
        light["bright"] or light["dim"] or light.get("emission") == "Darkness",
        "no emission",
    )
    providers = {
        r.concept(v, "observer_sense")
        for v in set(o.values())
        if r.links(v, "uses_concept", "observer_sense")
    }
    require(providers == {"glossary_darkvision"}, "observer definition")
    dark = r.mechanics("glossary_darkvision")
    require(dark["requires_within_range"] is True, "range")
    light.update(
        vision=dark["light_perception"], colors_in_dark=dark["darkness_colors"]
    )
    if light["origin"] in {"zone", "outline"}:
        require(re.fullmatch(r"[1-9]\d* feet", root["range"]), "origin range")
    terms["light"] = light
    return terms
