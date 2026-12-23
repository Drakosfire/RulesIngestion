"""Read owned healing effects alongside the frozen attack/save/lifecycle probe."""

from semantic_lifting.action_factory import casting_terms
from semantic_lifting.cleanse import lower as remove_conditions
from semantic_lifting.damage import Damage, pool, scaling
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import Review


def dice(data, owner, level, policy):
    count, sides = pool(data)
    terms = {
        f"base_d{sides}",
        "base_dice",
        "die_sides",
        "base_slot",
        "requires_touch",
        "adds_ability_modifier",
        "range_feet",
        f"additional_d{sides}_per_slot",
        f"extra_d{sides}_per_slot",
        "extra_dice_per_slot",
    }
    require(data.keys() <= terms, "unsupported healing term")
    require(("base_slot" in data) != ("minimum_slot" in owner), "base slot")
    base = data.get("base_slot", owner.get("minimum_slot"))
    normalized = {"base_slot": base}
    for k, v in data.items():
        if k.startswith(("extra_", "additional_")):
            field = k.replace("additional_", "extra_")
            require(field not in normalized, "duplicate growth")
            normalized[field] = v
    return {
        "base": count,
        "sides": sides,
        "growth": scaling(level, normalized, policy, count, sides),
    }


def lower(graph, key):
    r = Damage(graph, {})
    effect = r.single(key, "restores_hit_points")
    spec, modes = casting_terms(r, key)
    root = r.node(key)
    require(
        r.links(key, "has_rule") == {effect}
        and not modes
        and root.get("duration") == "Instantaneous"
        and spec["level"] > 0
        and spec["price"] == spec["turn_limit"] == 1,
        "recovery ownership",
    )
    node = r.node(effect)
    data = r.mechanics(effect)
    require(
        node.get("recipients") in ("one", "chosen")
        and r.concept(effect, "recipient") == "creature",
        "recipient",
    )
    r.node("creature")
    flags = [
        src["adds_ability_modifier"]
        for src in (data, node)
        if "adds_ability_modifier" in src
    ]
    require(len(flags) == 1 and flags[0] is True, "ability contribution")
    require(
        r.field(r.concept(effect, "ability_policy"), "subject") == "grant_instance",
        "ability provider",
    )
    table = r.concept(effect, "modifier")
    require(r.field(table, "argument") == "casting_score", "score")
    rows = r.field(table, "rows")
    require(isinstance(rows, list) and rows, "modifiers")
    modifiers = []
    for row in rows:
        require(
            isinstance(row, dict)
            and all(type(row.get(k)) is int for k in ("min", "max", "modifier"))
            and row["min"] == len(modifiers) + 1
            and row["min"] <= row["max"] <= 30,
            "modifier interval",
        )
        modifiers.extend([row["modifier"]] * (row["max"] - row["min"] + 1))
    require(len(modifiers) == 30, "modifier coverage")
    cap = r.mechanics(r.concept(effect, "recovery"))
    temp = r.mechanics(r.concept(effect, "temporary"))
    require(
        cap == {"cap": "maximum_hp", "excess": "lost"}
        and temp.get("restored_by_healing") is False
        and temp.get("counts_as_healing") is False,
        "healing policy",
    )
    data, visible, group = selection(data, node, root)
    require(
        root.get("casting_time") in {"Action", "Bonus Action"}
        and root.get("components"),
        "casting",
    )
    spec.update(
        op="restore_hp",
        target="chosen" if group else "single",
        **group,
        range=root["range"],
        visible=visible,
        casting_time=root["casting_time"],
        components=root["components"],
        modifiers=modifiers,
        policy=cap,
        restore_temporary=temp["restored_by_healing"],
        **dice(
            data, node, spec["level"], r.mechanics(r.concept(effect, "scale_basis"))
        ),
    )
    return {"id": key, "steps": [spec], "proof": r.proof, "edges": sorted(r.edges)}


def extend(graph, found):
    result = {}
    for key, (routes, holds) in found.items():
        cleanse = graph.links(key, "ends_conditions")
        if not cleanse and not graph.links(key, "restores_hit_points"):
            result[key] = (routes, holds)
            continue
        require(not routes, "competing recovery route")
        try:
            result[key] = (
                {"recovery": (remove_conditions if cleanse else lower)(graph, key)},
                holds,
            )
        except Review as exc:
            result[key] = (routes, {**holds, "recovery": str(exc)})
    return result


def selection(data, node, root):
    touch = data.get("requires_touch", False)
    data = dict(data)
    group = {}
    if node["recipients"] == "chosen":
        maximum = data.pop("maximum_targets", None)
        require(
            type(maximum) is int
            and 1 < maximum <= 6
            and not touch
            and "requires_visibility" not in node,
            "selection",
        )
        group["maximum_targets"] = maximum
        if node.get("visible_origin") is True:
            radius = data.pop("radius_feet", None)
            require(
                type(radius) is int and radius > 0 and "range_feet" not in data, "area"
            )
            data["range_feet"] = data.pop("origin_range_feet", None)
            group["radius_feet"] = radius
            visible = False
        else:
            require(
                data.pop("requires_visibility", None) is True
                and "visible_origin" not in node,
                "visibility",
            )
            visible = True
    else:
        visible = node.get("requires_visibility", False)
    require(
        type(touch) is bool
        and type(visible) is bool
        and (bool(group) or touch != visible),
        "eligibility",
    )
    if touch:
        require(root.get("range") == "Touch" and "range_feet" not in data, "touch")
    else:
        distance = data.get("range_feet")
        require(
            type(distance) is int
            and distance > 0
            and root.get("range") == f"{distance} feet",
            "visible range",
        )
    return data, visible, group
