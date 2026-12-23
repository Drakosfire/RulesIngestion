"""Follow the prevented operation on a melee hit and its turn-relative bound."""

from semantic_lifting.damage import positive, scaling
from semantic_lifting.reviewed import require


def melee_hit(r, key, e, level):
    require(
        type(level) is int
        and level == 0
        and r.field(key, "range") == "Touch"
        and r.field(key, "components") == "V, S"
        and r.field(key, "duration") == "Instantaneous"
        and r.field(key, "casting_time") == "Action"
        and positive(r.field(e, "attack_count")) == 1
        and not any(
            r.links(e, "uses_concept", role)
            for role in (
                "ranged_spell_attack",
                "on_hit_condition",
                "temporary_speed_reduction",
                "one_per_ray",
                "separate_beam_attacks",
                "cantrip_damage_scaling",
            )
        ),
        "unsupported melee terms",
    )
    for role, anchor in (
        ("hit_recipient", "creature"),
        ("expires_by_turn", "initiative_order"),
    ):
        require(r.concept(e, role) == anchor, role)
        r.node(anchor)
    blocked = r.concept(e, "hit_temporarily_prevents")
    op = r.field(blocked, "operation")
    terms = dict(r.mechanics(e))
    if op == "regain_hp":
        require(
            terms.pop("blocks_regaining_hp_until", None) == "end_caster_next_turn",
            "HP boundary",
        )
        expires = "source_next_end"
    else:
        require(
            op == "opportunity_attack"
            and r.mechanics(blocked)["action"] == "Reaction"
            and terms.pop("blocked_attack", None) == "Opportunity Attack"
            and terms.pop("until", None) == "start_of_targets_next_turn",
            "attack boundary",
        )
        expires = "target_next_start"
    sides = positive(r.field(e, "die_sides"))
    require(sides in (4, 6, 8, 10, 12), "die")
    owners = {e}
    if r.links(e, "uses_concept", "cantrip_level_scaling"):
        upgrade = r.concept(e, "cantrip_level_scaling")
        owners.add(upgrade)
        table = r.mechanics(upgrade)
        require(
            set(table) == {"dice_by_minimum_character_level"}
            and set(terms) == {"attack", f"base_d{sides}", "type"}
            and terms["attack"] == "melee_spell_attack"
            and not {"damage_type", "dice_by_level"} & r.node(e).keys(),
            "split damage",
        )
        tiers = table["dice_by_minimum_character_level"]
        count = positive(terms[f"base_d{sides}"])
        damage = terms["type"]
    else:
        require(not terms, "unconsumed consequence")
        tiers = r.field(e, "dice_by_level")
        count = 1
        damage = r.field(e, "damage_type")
    require(
        r.links(key, "has_rule") == owners
        and isinstance(damage, str)
        and damage.strip(),
        "melee ownership",
    )
    growth = scaling(
        0,
        {"dice_at_minimum_character_level": tiers},
        r.mechanics(r.concept(e, "character_level_scaling")),
        count,
        sides,
    )
    require([level for level, _ in growth["tiers"]] == [1, 5, 11, 17], "cantrip tiers")
    return {
        "count": 1,
        "dice": count,
        "kind": damage,
        "sides": sides,
        "growth": growth,
        "scale": "dice",
        "delivery": "melee",
        "on_hit": {"kind": "prevent", "operation": op, "expires": expires},
    }
