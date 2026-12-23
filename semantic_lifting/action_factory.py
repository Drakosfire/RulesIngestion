"""Compose existing operators. No actor facts or fixture names enter the compiler."""

from semantic_lifting.consequences import distance
from semantic_lifting.damage import Damage
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one


def casting_terms(r, key):
    require(r.field(key, "kind") == "Spell", "not a spell")
    level = r.field(key, "level")
    require(type(level) is int and 0 <= level <= 9, "level")
    if level:
        cost = r.mechanics("spell_slot_expenditure")
        limit = r.mechanics(r.single("spell_slot_expenditure", "turn_limit"))
        require(
            cost["requires_slot_at_least_spell_level"]
            and not limit["applies_to_slotless_casts"],
            "cost scope",
        )
        price = cost["slots_spent_on_cast"]
        cap = limit["slot_spends_for_casting_per_turn"]
    else:
        price = r.mechanics("spell_cantrip_no_slot")["slots_spent"]
        require(price == 0, "cantrip")
        cap = None
    modes = r.links(key, "uses_concept", "duration_mode")
    for mode in modes:
        r.node(mode)
    spec = {
        "level": level,
        "price": price,
        "turn_limit": cap,
        "concentration": "concentration" in modes,
    }
    return spec, modes


def lower(graph, key, life=None):
    r = Damage(graph, {})
    spec, modes = casting_terms(r, key)
    if life is None:
        op = r.lower(key)
        effect = r.single(key, "deals_damage")
        if "selection" in op:
            spec.update(target="selected_recipients")
        elif op["scope"] == "simultaneous":
            links = r.links(effect, "uses_concept")
            require("creature" in links, "area")
            r.node("creature")
            data = r.mechanics(effect)
            shape = r.links(effect, "uses_concept", "area_shape")
            if "mixed" in op:
                spec.update(target="area_members", radius=op["mixed"]["radius"])
            elif "cone_feet" in data and "area_effect" not in op:
                require(
                    shape == {"glossary_cone"}
                    and r.field(key, "range") == "Self"
                    and not ({"glossary_line", "sphere", "glossary_cube"} & links)
                    and not r.links(effect, "uses_concept", "spell_area_shape")
                    and not r.links(effect, "uses_concept", "contiguous_cube_area"),
                    "conflicting area",
                )
                r.node("glossary_cone")
                spec.update(
                    target="area_members",
                    shape="cone",
                    extent=distance(data["cone_feet"]),
                )
            elif "maximum_cubes" in data or r.links(
                effect, "uses_concept", "contiguous_cube_area"
            ):
                require(
                    not shape
                    and r.concept(effect, "contiguous_cube_area") == "glossary_cube"
                    and not r.links(effect, "uses_concept", "spell_area_shape")
                    and not ({"glossary_line", "sphere", "glossary_cone"} & links)
                    and data.get("requires_adjacent_cube_for_each") is True
                    and set(data)
                    == {
                        "cube_feet",
                        "maximum_cubes",
                        "range_feet",
                        "damage_type",
                        "dice",
                        "die_sides",
                        "save",
                        "success_divisor",
                        "requires_adjacent_cube_for_each",
                    },
                    "linked cube shape",
                )
                r.node("glossary_cube")
                reach = distance(data["range_feet"])
                limit = distance(data["maximum_cubes"])
                require(
                    limit >= 2 and r.field(key, "range") == f"{reach} feet",
                    "linked cube range",
                )
                spec.update(
                    target="area_members",
                    shape="adjacent_cubes",
                    extent=distance(data["cube_feet"]),
                    maximum_cubes=limit,
                    range_feet=reach,
                )
            elif "glossary_cube" in links or "cube_feet" in r.node(effect):
                require(
                    not shape
                    and r.concept(effect, "spell_area_shape") == "glossary_cube"
                    and not ({"glossary_line", "sphere", "glossary_cone"} & links)
                    and not (
                        {
                            "line_length_feet",
                            "line_width_feet",
                            "radius_feet",
                            "cone_feet",
                        }
                        & data.keys()
                    )
                    and r.field(key, "range") == "Self",
                    "cube shape",
                )
                r.node("glossary_cube")
                spec.update(
                    target="area_members",
                    shape="cube",
                    extent=distance(r.field(effect, "cube_feet")),
                )
            elif (
                "glossary_line" in shape
                or {"line_length_feet", "line_width_feet"} & data.keys()
            ):
                require(
                    shape == {"glossary_line"}
                    and "sphere" not in links
                    and not {"cone_feet", "radius_feet"} & data.keys(),
                    "ambiguous line",
                )
                r.node("glossary_line")
                length, width = (
                    data.get("line_length_feet"),
                    data.get("line_width_feet"),
                )
                require(
                    all(type(x) is int and x > 0 for x in (length, width)),
                    "line dimensions",
                )
                spec.update(
                    target="area_members", shape="line", extent=length, width=width
                )
            elif "area_effect" in op:
                if "sphere" in links:
                    require(not shape and "cone_feet" not in data, "ambiguous area")
                    r.node("sphere")
                    shape_name, extent = "sphere", data.get("radius_feet")
                else:
                    require(
                        shape == {"glossary_cone"} and "radius_feet" not in data, "cone"
                    )
                    r.node("glossary_cone")
                    shape_name, extent = "cone", data.get("cone_feet")
                require(type(extent) is int and extent > 0, "extent")
                spec.update(target="area_members", shape=shape_name, extent=extent)
            else:
                require("sphere" in links, "area")
                r.node("sphere")
                spec.update(
                    target="area_members",
                    radius=r.field(
                        effect,
                        "radius_feet"
                        if "object_damage" in op or "delayed" in op
                        else "mechanics.radius_feet",
                    ),
                )
        else:
            spec.update(target="single")
        require(not modes, "unsupported damage duration")
        spec.update(op=op["op"], damage=op, ability=op["ability"])
    else:
        rules = r.links(key, "has_rule")
        select = one([i for i in rules if "choice" in graph.nodes[i]], "target choice")
        require(
            r.field(select, "choice") == "caster_selects_eligible_creatures"
            and r.concept(select, "eligible_target") == "creature"
            and r.concept(select, "duration_mode") == life["maintenance"]["mode"]
            and spec["concentration"],
            "selection scope",
        )
        entry = life["entry"]
        stage = life["stages"][entry]
        require(
            entry in rules and r.concept(entry, "save_ability") == stage["ability"],
            "entry",
        )
        r.node(entry)
        spec.update(
            op="lifecycle",
            target="choose_eligible",
            radius=r.field(select, "radius_ft"),
            ability=stage["ability"],
            exceptions=stage["exceptions"],
        )
    return {"id": key, "steps": [spec], "proof": r.proof, "edges": sorted(r.edges)}


def compile_factory(
    graph, meta, batch, life, rev, *, recoveries=(), conditions=(), temporary=()
):
    routes = []
    for route in batch["decision"]["routes"]:
        row = lower(graph, route["id"])
        binding = route["steps"][0]
        spec = row["steps"][0]
        require(
            binding["scope"] == spec["damage"]["scope"]
            and binding["ability"] == spec["ability"],
            "batch mismatch",
        )
        spec["program"] = binding["damage"]
        routes.append(row)
    row = lower(graph, life["rule_id"], life["decision"]["lifecycle"])
    row["steps"][0]["program"] = life["canonical_sha256"]
    routes.append(row)
    for operation, group in (
        (("restore_hp", "end_conditions"), recoveries),
        (("grant_temporary_hp",), temporary),
        (("save_condition",), conditions),
    ):
        for item in group:
            (step,) = item["steps"]
            require(
                step["op"] in operation and all(r["id"] != item["id"] for r in routes),
                "ambiguous factory operation",
            )
            routes.append(
                {**item, "steps": [{**step, "program": digest(canonical(item))}]}
            )
    units = {
        i: graph.evidence[i]
        for row in routes
        for ids in row["proof"].values()
        for i in ids
    }
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": "action_factory",
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {"routes": routes, "batch": batch["canonical_sha256"]},
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.action_factory", "revision": rev},
        "review": meta["review"],
    }
    return {**body, "canonical_sha256": digest(canonical(body))}
