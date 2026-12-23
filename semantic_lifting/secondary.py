"""Read selected recipients separately from the amount each saves against."""

from semantic_lifting.direct_save import cover_policy
from semantic_lifting.reviewed import require


def selected(r, root, effect, owner):
    targets = r.mechanics(owner)
    up = r.concept(owner, "additional_bolts_and_targets")
    growth = r.mechanics(up)
    terms = r.mechanics(effect)
    policy = r.concept(up, "scale_basis")
    require(
        r.links(root, "has_rule") == {owner, effect, up}
        and len({owner, effect, up}) == 3
        and r.concept(owner, "each_target_save_and_damage") == effect
        and "creature" in r.links(owner, "uses_concept")
        and r.concept(effect, "scale_basis") == policy
        and r.field(effect, "recipients") == "simultaneous"
        and r.field(effect, "slot_damage_policy") == "fixed"
        and r.field(effect, "successful_save") == "fraction"
        and r.field(root, "duration") == "Instantaneous"
        and r.field(root, "casting_time") == "Action"
        and r.field(root, "components"),
        "selection ownership",
    )
    r.node("creature")
    base = {"id", "type", "claim", "mechanics"}
    require(
        r.node(root).keys()
        <= {
            "id",
            "type",
            "claim",
            "level",
            "kind",
            "name",
            "classes",
            "school",
            "duration",
            "range",
            "casting_time",
            "components",
        }
        and r.node(owner).keys() == base | {"ignored_save_cover"}
        and r.node(up).keys() == base
        and r.node(effect).keys()
        == base | {"slot_damage_policy", "recipients", "successful_save"}
        and targets.keys()
        == {
            "base_secondary_count",
            "first_range_feet",
            "first_visible_required",
            "secondary_from_first_feet",
            "target_kinds",
            "unique_targets",
        }
        and growth.keys() == {"base_slot", "extra_secondary_per_slot"}
        and targets["unique_targets"] is True
        and targets["first_visible_required"] is True
        and targets["target_kinds"] == ["creature", "object"]
        and r.field(root, "range") == f"{targets['first_range_feet']} feet"
        and growth["base_slot"] == r.field(root, "level")
        and all(
            type(x) is int and x > 0
            for x in [
                *growth.values(),
                targets["first_range_feet"],
                targets["base_secondary_count"],
                targets["secondary_from_first_feet"],
            ]
        ),
        "target growth",
    )
    require(r.field(owner, "ignored_save_cover") == [], "unsupported cover exception")
    direct = cover_policy(r, owner, terms, [])
    # Only the first must be seen. Every recipient needs a clear path.
    direct["visible"] = False
    dice = [k for k in terms if k.startswith("dice_d") and k[6:].isdigit()]
    require(
        len(dice) == 1 and terms.keys() == {"type", "save", "success_divisor", dice[0]},
        "fixed dice",
    )
    key = dice[0]
    normalized = {k: v for k, v in terms.items() if k != key}
    normalized.update(dice=terms[key], die_sides=int(key[6:]))
    return normalized, {"selection": {**targets, **growth}, "direct": direct}
