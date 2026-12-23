"""Project a type test on the initial save. Keep objects outside actor resolution."""

from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def typed(r, action, effect, scale):
    root = r.node(action)
    rule = r.node(effect)
    terms = r.mechanics(effect)
    domain = r.concept(effect, "save_type_domain")
    tags = r.field(domain, "values")
    require(
        domain == "glossary_creature_type"
        and isinstance(tags, list)
        and all(isinstance(t, str) and t.strip() for t in tags)
        and len(set(tags)) == len(tags),
        "creature types",
    )
    require(
        r.concept(effect, "recipient_kind") == "creature"
        and r.concept(effect, "successful_save_rounding_context")
        == "fraction_round_down"
        and r.field(action, "duration") == "Instantaneous"
        and r.field(action, "casting_time") == "Action"
        and r.field(action, "components")
        and rule.get("successful_save") == "fraction",
        "typed scope",
    )
    r.node("creature")
    base = {"id", "type", "claim", "mechanics"}
    keys = base | {"recipients", "successful_save"}
    area = rule.get("recipients") == "simultaneous"
    # Normalize the two native damage layouts independently of the save operation.
    data = dict(terms)
    if "automatic_failure_type" in data:
        tag = data.pop("automatic_failure_type")
        op = "fail"
    else:
        choices = data.pop("disadvantaged_creature_types", None)
        require(isinstance(choices, list) and len(choices) == 1, "one type")
        tag = choices[0]
        require(
            isinstance(tag, str)
            and r.concept(effect, tag.lower() + "_saving_throw") == "disadvantage",
            "save mode",
        )
        r.node("disadvantage")
        op = "disadvantage"
    require(tag in tags, "unknown creature type")
    roles = [
        edge["role"]
        for edge in r.g.edges
        if edge["subject"] == effect and edge.get("role", "").endswith("_saving_throw")
    ]
    require(
        roles == ([tag.lower() + "_saving_throw"] if op == "disadvantage" else []),
        "competing type exceptions",
    )
    require(
        root.keys()
        <= {
            "id",
            "type",
            "claim",
            "kind",
            "name",
            "level",
            "school",
            "classes",
            "components",
            "casting_time",
            "range",
            "duration",
            "mechanics",
        },
        "unhandled root term",
    )
    result = {"type_save": {"type": tag, "op": op}}
    if area:
        require(
            "mechanics" not in root
            and effect == scale
            and r.links(action, "has_rule") == {effect}
            and not r.links(action, "uses_concept", "alternative_target")
            and rule.keys() == keys | {"radius_feet", "object_damage"}
            and data.keys()
            == {
                "base_dice",
                "base_slot",
                "damage_type",
                "die_sides",
                "higher_slot_extra_dice",
                "save_ability",
                "successful_save_divisor",
            }
            and r.concept(effect, "object_damage_amount") == r.concept(effect, "amount")
            and r.concept(effect, "spell_area_shape") == "sphere"
            and type(rule["radius_feet"]) is int
            and rule["radius_feet"] > 0
            and rule["object_damage"]
            == {
                "requires": ["nonmagical"],
                "exclude": ["worn", "carried"],
                "amount": "shared_roll",
            },
            "unbound sphere or object terms",
        )
        result["object_damage"] = rule["object_damage"]
        data["save"] = data.pop("save_ability")
        data["success_divisor"] = data.pop("successful_save_divisor")
        data["extra_dice_per_slot"] = data.pop("higher_slot_extra_dice")
    else:
        alt = r.concept(action, "alternative_target")
        die = one([k for k in data if k.startswith("base_d")], "damage pool")
        require(
            len({alt, scale, effect}) == 3
            and r.links(action, "has_rule") == {alt, scale, effect}
            and r.concept(effect, "alternative_noncreature_plant_target") == alt
            and r.mechanics(alt)
            == {
                "effect": "withers_and_dies",
                "requires_nonmagical_noncreature_plant": True,
                "save": False,
            }
            and rule.keys() == keys
            and r.node(scale).keys() == r.node(alt).keys() == base
            and r.mechanics(scale).keys()
            == {"base_slot", "extra_d" + die[6:] + "_per_slot"}
            and data.keys()
            == {die, "save", "type", "success_divisor", "visible_required"}
            and data["visible_required"] is True
            and rule.get("recipients") == "one"
            and r.mechanics(action).keys() == {"range_feet"}
            and r.field(action, "range")
            == str(r.mechanics(action)["range_feet"]) + " feet",
            "alternative target",
        )
        result.update(visible=True, alternative=r.mechanics(alt))
    return data, result
