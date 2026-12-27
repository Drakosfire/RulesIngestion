"""Lower closed native owner sets into independent event contributions."""

import re
from semantic_lifting import activation, compose
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, positive
from semantic_lifting.reviewed import canonical, digest, require


def collect(r, key):
    fields, owners, domains = {}, {}, set()
    for o in sorted(r.links(key, "has_rule")):
        spec = r.field(o, "semantics")
        m = r.mechanics(o)
        require(spec.get("linked_fields") == sorted(m) and m, "owner inventory")
        require(key in r.links(o, "uses_concept"), "unbound owner")
        domains.add(spec.get("domain"))
        for k, v in m.items():
            if k == "radius_feet" and spec.get("radius_role"):
                k = spec["radius_role"] + "_" + k
            if (
                spec.get("domain") == "interaction"
                and spec.get("reviewed_role") == "appearance"
            ):
                if k == "action" and "needs_destination_within_range" in m:
                    k = "move_action"
                if k == "requires_concentration" and "threshold_slot" in m:
                    k = "upcast_concentration"
                if k == "scope" and "mask_creature_type" in m:
                    k = "mask_scope"
            if k in {"shape", "radius_feet"} and spec.get("geometry_owner"):
                k = spec["geometry_owner"] + "_" + k
            require(k not in fields, "competing " + k)
            fields[k] = v
            owners[k] = o
    require(len(domains) == 1 and None not in domains, "event domain")
    return domains.pop(), fields, owners


def take(m, *keys):
    names = [k for k in keys if k in m]
    require(names, "missing " + keys[0])
    first = m.pop(names[0])
    for k in names[1:]:
        require(canonical(m.pop(k)) == canonical(first), "conflicting " + k)
    return first


def growth(m, level, sides):
    keys = [
        f"extra_d{sides}_per_slot",
        f"additional_d{sides}_per_slot",
        "higher_slot_extra_dice",
    ]
    if not any(k in m for k in keys):
        return {}
    require(level > 0 and m.pop("base_slot", None) == level, "slot base")
    return dict(
        growth=dict(basis="slot", base=level, increment=positive(take(m, *keys)))
    )


def dice(m, level):
    if "extra_dice" in m:
        match = re.fullmatch(r"([1-9]\d*)d([1-9]\d*)", m.pop("extra_dice"))
        require(match, "extra dice")
        count, sides = map(int, match.groups())
    else:
        names = [f for f in m if re.fullmatch(r"base_(?:damage_|radiant_)?d\d+", f)]
        require(len(names) == 1, "damage dice")
        name = names[0]
        count = positive(m.pop(name))
        sides = int(name.rsplit("d", 1)[1])
        require(
            m.pop("die_sides", sides) == sides
            and m.pop("base_dice_per_event", count) == count,
            "damage basis",
        )
    kind = take(m, "damage_type", "type")
    require(
        isinstance(kind, str) and kind and sides in {4, 6, 8, 10, 12}, "damage terms"
    )
    return dict(kind=kind, count=count, sides=sides, **growth(m, level, sides))


def critical(r, owner):
    policy = r.mechanics(r.concept(owner, "additional_attack_dice"))
    require(
        policy
        == dict(
            dice_rolls_each=2, includes_other_attack_dice=True, modifier_applications=1
        ),
        "critical dice policy",
    )
    return policy["dice_rolls_each"]


def hits(r, spec, root, m, owners):
    bonus = spec["activation"].get("bonus", {})
    prior = bonus.get("after") == "hit"
    require(root["range"] == "Self" and bonus, "hit casting scope")
    if "mechanics" in root:
        require(
            prior
            and root["mechanics"]
            == dict(
                action="Bonus Action",
                timing="immediately_after_hit",
                trigger_attacks=[
                    "melee_weapon" if k == "melee_weapon" else "unarmed_strike"
                    for k in bonus["kinds"]
                ],
            ),
            "attack eligibility",
        )
    if "failed_condition" in m:
        require(prior and bonus["creature"] and spec.get("duration"), "condition gate")
        o = owners["failed_condition"]
        label = take(m, "failed_condition")
        require(
            label == "Restrained"
            and m.pop("requires_creature_target", None) is True
            and {"saving_throw", "glossary_restrained"} <= r.links(o, "uses_concept")
            and r.field(o, "semantics.on_failure") == "grant_condition",
            "condition link",
        )
        definition = r.mechanics(
            r.concept("glossary_restrained", "condition_definition")
        )
        require(
            definition
            == dict(
                speed_zero=True,
                disadvantage_saves=["Dexterity"],
                attack_roll_modifiers=["incoming_advantage", "outgoing_disadvantage"],
            ),
            "incomplete definition",
        )
        r.node("saving_throw")
        save = dict(
            ability=take(m, "save"),
            sizes=take(m, "advantaged_sizes"),
            condition=label,
            grant=definition,
        )
        require(save["sizes"] == ["Large", "Huge", "Gargantuan"], "size tier")
        require(take(m, "event") == "start_of_targets_turn", "retry event")
        o = owners["check"]
        for role, concept in [
            ("escape_cost", "action_general"),
            ("escape_dc", "spell_save_dc"),
            ("escape_skill", "skill_athletics"),
        ]:
            require(r.concept(o, role) == concept, "escape dependency")
            r.node(concept)
        skill = take(m, "check")
        require(
            skill == "Strength (Athletics)" and take(m, "helper_within_reach") is True,
            "assisted escape",
        )
        return dict(
            hit=dict(when="trigger", save=save),
            turn_start=dict(pool=dice(m, spec["level"])),
            escape=dict(skill=skill, action="Action"),
        )
    terms = {}
    if not prior:
        require(
            m.pop("requires_hit", None) is True
            and m.pop("requires_weapon_attack", None) is True
            and m.pop("weapon_damage_rider", None) is True
            and spec.get("duration"),
            "weapon hit predicate",
        )
        terms["attacks"] = ["weapon", "melee_weapon"]
        owner = owners["weapon_damage_rider"]
    else:
        require(
            "hit_rider" in m
            or "target_turn_event_order" in m
            or "base_radiant_d6" in m,
            "unbound hit consequence",
        )
        owner = owners.get(
            "hit_rider",
            owners.get("target_turn_event_order", owners.get("base_radiant_d6")),
        )
        require(m.pop("hit_rider", True) is True, "hit predicate")
    require(
        r.field(owner, "semantics.recipient") == ("hit_target" if prior else "caster"),
        "recipient",
    )
    d = dice(m, spec["level"])
    terms.update(
        when="trigger" if prior else "attack", critical=critical(r, owner), pool=d
    )
    if "bonus_targets" in m:
        kinds = m.pop("bonus_targets")
        require(
            isinstance(kinds, list)
            and kinds
            and all(isinstance(k, str) and k for k in kinds),
            "target types",
        )
        terms["bonus"] = dict(
            types=sorted(kinds), count=positive(take(m, f"bonus_target_d{d['sides']}"))
        )
    result = dict(hit=terms)
    if "target_turn_event_order" in m:
        ability = take(m, "save")
        require(
            prior
            and spec.get("duration")
            and m.pop("repeat_burn", None) is True
            and m.pop("target_turn_event_order") == ["damage", ability + " save"]
            and r.concept(owner, "release_on_success") == "saving_throw",
            "ordered retry",
        )
        r.node("saving_throw")
        result["turn_start"] = dict(pool=d, release=ability)
    return result


def lower(g, key, units, *, components_only=False):
    r = Damage(g, {})
    root = r.node(key)
    domain, m, owners = collect(r, key)
    spec, _ = casting_terms(r, key)
    spec.update(activation=activation.project(r, key, units), recipient="selected")
    if domain in ("light", "combined") and root["duration"] == "Until dispelled":
        require(
            take(m, "until_dispelled") is True
            and "Duration: Until dispelled"
            in " ".join(units.get(j, "") for j in r.proof[key]),
            "permanent duration",
        )
        life = dict(until_dispelled=True, concentration=False)
    else:
        life = compose.lifetime(r, key, root, units)
    if life:
        spec.update(duration=life, concentration=life["concentration"])
    if domain == "interaction":
        from semantic_lifting.interaction import project

        terms = project(r, spec, key, root, m, owners)
    elif domain in ("light", "combined"):
        from semantic_lifting.illumination import project

        terms = project(r, spec, root, m, owners)
    elif domain == "grant":
        from semantic_lifting.granted import project

        terms = project(r, spec, root, m, owners)
    else:
        require(domain == "hit", "unsupported event domain")
        terms = hits(r, spec, root, m, owners)
    require(not m, "unbound " + ",".join(sorted(m)))
    spec["steps"] = [dict(op="linked_action", ports=dict(subscriptions=terms))]
    return dict(
        program=spec,
        proof=r.proof,
        edges=sorted(r.edges),
        sha256=digest(canonical(spec)),
    )
