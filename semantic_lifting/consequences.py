"""Lower independently triggered movement and sound from the owning effect."""

from semantic_lifting.reviewed import require


def distance(n):
    require(type(n) is int and 0 < n <= 99999, "distance")
    return n


def consequences(r, owner, rule, data):
    # Closed declarations distinguish an absent effect from a missing field.
    require(
        {"push_on", "push_direction", "object_requirements", "audible_feet"}
        <= rule.keys(),
        "incomplete consequence review",
    )
    result = []
    trigger = rule["push_on"]
    objects = rule["object_requirements"]
    if trigger is not None or objects is not None:
        require(rule["push_direction"] == "away_from_caster", "direction")
        feet = distance(data.get("push_feet"))
    else:
        require(
            "push_feet" not in data and rule["push_direction"] is None,
            "unexpected push",
        )
    if trigger is not None:
        require(
            trigger in ("failure", "success")
            and r.concept(owner, "recipient") == "creature",
            "movement trigger",
        )
        r.node("creature")
        result.append({"when": trigger, "kind": "push_away", "feet": feet})
    if objects is not None:
        require(
            objects == ["unsecured", "entirely_inside"]
            and r.concept(owner, "object_recipient") == "rules_object",
            "object eligibility",
        )
        r.node("rules_object")
        result.append(
            {"when": "cast", "kind": "push_unsecured_inside_away", "feet": feet}
        )
    else:
        require(
            not r.links(owner, "uses_concept", "object_recipient"), "unbound objects"
        )
    if rule["audible_feet"] is not None:
        result.append(
            {"when": "cast", "kind": "audible", "feet": distance(rule["audible_feet"])}
        )
    require(result, "empty consequences")
    return result


def movement_terms(r, owner, rule, data):
    effects = consequences(r, owner, rule, data)
    require(
        data.keys() - {"push_feet"}
        == {
            "base_dice",
            "base_slot_level",
            "die_sides",
            "extra_dice_per_slot_level",
            "success_divisor",
        },
        "unexpected movement terms",
    )
    normalized = dict(data)
    normalized["base_slot"] = normalized.pop("base_slot_level")
    normalized["extra_dice_per_slot"] = normalized.pop("extra_dice_per_slot_level")
    normalized.update(save=rule.get("save"), damage_type=rule.get("damage_type"))
    return normalized, effects
