"""Normalize equal pools without collapsing their defense identities."""

import re

from semantic_lifting.consequences import distance
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def mixed(r, action, effect):
    root, rule, data = r.node(action), r.node(effect), r.mechanics(effect)
    fixed = "slot_damage_policy" in rule
    require(
        root.keys()
        == {
            "id",
            "type",
            "name",
            "claim",
            "classes",
            "kind",
            "level",
            "components",
            "school",
            "range",
            "casting_time",
            "duration",
        }
        and root["duration"] == "Instantaneous"
        and root["casting_time"] == "Action"
        and root["components"]
        and root["range"]
        and rule.keys()
        == {
            "id",
            "type",
            "claim",
            "mechanics",
            "recipients",
            "successful_save",
            "fraction_scope",
            "allocation_scope",
        }
        | ({"slot_damage_policy"} if fixed else set())
        and rule["fraction_scope"] == "each_type"
        and rule["allocation_scope"] == "one_event"
        and rule["recipients"] == "simultaneous"
        and rule["successful_save"] == "fraction"
        and r.concept(effect, "recipient_kind") == "creature"
        and r.concept(effect, "component_type") == "damage_type"
        and r.concept(effect, "component_domain") == "glossary_damage_types_table"
        and r.concept(effect, "resolution") == "saving_throw"
        and r.concept(effect, "success_policy") == "save_damage_half",
        "mixed amount policy",
    )
    roles = {
        e.get("role")
        for e in r.g.edges
        if e["subject"] == effect and e["predicate"] == "uses_concept"
    }
    require(
        roles
        <= {
            None,
            "component_type",
            "component_domain",
            "resolution",
            "recipient_kind",
            "distribution",
            "scale_basis",
            "save_ability",
            "amount",
            "success_policy",
            "area_shape",
            "each_impact_area",
            "object_damage",
        },
        "unsupported mixed role",
    )
    # Native damage_type uses legacy PDF references. Read no values from it.
    # The joined glossary table supplies the proof and type vocabulary.
    domain = {row[0] for row in r.field("glossary_damage_types_table", "rows")}
    radius = distance(data.get("radius_feet"))
    objects = r.links(effect, "uses_concept", "object_damage")
    require(r.links(action, "has_rule") == {effect} | objects, "mixed owners")
    if fixed:
        require(
            data.keys()
            == {
                "failure_damage",
                "maximum_applications",
                "point_requirements",
                "points",
                "radius_feet",
                "save_ability",
                "success_divisor",
            }
            and type(data["maximum_applications"]) is int
            and data["maximum_applications"] == 1
            and data["point_requirements"] == ["visible", "ground", "in_range"]
            and r.concept(effect, "each_impact_area") == "sphere"
            and not r.links(effect, "uses_concept", "area_shape"),
            "point union",
        )
        r.node("sphere")
        damage = data["failure_damage"]
        require(isinstance(damage, dict), "typed pools")
        kinds = sorted(damage)
        pool = one(set(damage.values()), "equal pools")
        match = re.fullmatch(r"([1-9][0-9]?)d([1-9][0-9]?)", pool)
        require(match, "fixed dice")
        count, sides = map(int, match.groups())
        owner = one(objects, "object damage")
        require(
            r.node(owner).keys() == {"id", "type", "claim", "mechanics"}
            and r.mechanics(owner)
            == {
                "flammable_object_burns": True,
                "object_requirements": ["nonmagical", "not_worn_or_carried", "in_area"],
            }
            and r.mechanics(owner)["flammable_object_burns"] is True
            and r.concept(owner, "object_condition") == "glossary_burning",
            "object terms",
        )
        r.node("glossary_burning")
        geometry = {
            "points": distance(data["points"]),
            "requirements": data["point_requirements"],
            "maximum_applications": 1,
        }
        extra = {
            "object_damage": {
                "amount": "shared_roll",
                "exclude": ["worn", "carried"],
                "requires": ["nonmagical"],
                "ignite": "flammable",
            }
        }
        terms = {
            "save": data["save_ability"],
            "success_divisor": data["success_divisor"],
            "dice": count,
            "die_sides": sides,
        }
    else:
        field = one(
            [k for k in data if re.fullmatch(r"base_d[1-9][0-9]?_each", k)],
            "scaled pool",
        )
        sides = int(field[6:-5])
        increment = f"extra_d{sides}_per_slot"
        require(
            not objects
            and data.keys()
            == {
                field,
                increment + "_each",
                "base_slot",
                "damage_types",
                "height_feet",
                "radius_feet",
                "range_feet",
                "save",
            }
            and root["range"] == f"{distance(data['range_feet'])} feet"
            and r.concept(effect, "area_shape") == "glossary_cylinder"
            and not r.links(effect, "uses_concept", "each_impact_area"),
            "cylinder",
        )
        r.node("glossary_cylinder")
        kinds = data["damage_types"]
        geometry = {"height": distance(data["height_feet"])}
        extra = {}
        terms = {
            "save": data["save"],
            "success_divisor": r.mechanics("save_damage_half")["divisor"],
            "base_dice": data[field],
            "die_sides": sides,
            "base_slot": data["base_slot"],
        }
        terms[increment] = data[increment + "_each"]
    require(
        isinstance(kinds, list)
        and len(kinds) == len(set(kinds)) == 2
        and set(kinds) <= domain,
        "distinct types",
    )
    terms["damage_type"] = " + ".join(kinds)
    extra["mixed"] = dict(
        types=kinds,
        fraction=rule["fraction_scope"],
        allocation=rule["allocation_scope"],
        radius=radius,
        **geometry,
    )
    return terms, extra
