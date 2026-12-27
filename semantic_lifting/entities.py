"""Lower linked creature definitions and separately scoped creation and authority."""

import re
from semantic_lifting.communication import fixed
from semantic_lifting.disclosure import count, strings
from semantic_lifting.interaction import extent
from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import take


def inventory(r, k):
    data = dict(r.mechanics(k))
    require(
        sorted(data) == r.field(k, "semantics.linked_fields"),
        "incomplete linked profile",
    )
    return data


def attacks(r):
    terms = [
        r.mechanics(k)
        for k in ("attack_natural_1", "attack_natural_20")
        if "attack_hit" in r.links(k, "exception_to")
    ]
    require(
        len(terms) == 2 and {x["natural_roll"] for x in terms} == {1, 20},
        "attack rules",
    )
    return terms


def form(r, body):
    block = inventory(r, body)
    actions = {}
    for k in sorted(r.links(body, "uses_concept")):
        node = r.g.nodes[k]
        if (
            "linked_fields" not in node.get("semantics", {})
            or "agency" in node["semantics"]
        ):
            continue
        part = inventory(r, k)
        if "weapon" in part:
            name = take(part, "weapon")
            base = take(part, "damage")
            expr = re.fullmatch(r"([1-9][0-9]*)d([1-9][0-9]*)\+([0-9]+)", base["dice"])
            require(
                expr
                and name not in actions
                and not part.keys() - {"range", "long", "attack_bonus"},
                "unsupported attack",
            )
            actions[name] = dict(
                **part,
                kind=base["type"],
                dice=int(expr[1]),
                sides=int(expr[2]),
                bonus=int(expr[3]),
            )
        elif "after_success_hp" in part:
            fixed(part, dc_adds_damage_taken=True, excludes_critical_hit=True)
            block["survival"] = part
        elif "rend_attacks_slot_divisor" in part:
            fixed(
                part,
                attack_from_caster=True,
                add_slot_damage=True,
                dc_from_caster=True,
                choose_breath_at_cast=True,
                breath_uses_per_multiattack=1,
            )
            actions["Rend"] = dict(
                range=count(take(part, "reach")),
                dice=1,
                sides=count(take(part, "rend_die_sides")),
                kind=take(part, "rend_damage_type"),
                bonus=count(take(part, "rend_damage_bonus")),
                add_level=True,
                attack_from_caster=True,
            )
            block.update(
                multiple=count(take(part, "rend_attacks_slot_divisor")),
                burst=dict(
                    save=take(part, "save"),
                    cone=count(take(part, "cone_feet")),
                    dice=count(take(part, "breath_damage_dice")),
                    sides=count(take(part, "breath_die_sides")),
                    divide=count(take(part, "breath_success_divisor")),
                ),
            )
            require(not part, "unbound attack")
        else:
            require(not part.keys() & block.keys(), "ambiguous property")
            block.update(part)
    require(
        actions
        and {
            "body",
            "size",
            "creature_type",
            "abilities",
            "speeds",
            "immunities",
            "senses",
            "languages",
        }
        <= block.keys(),
        "incomplete statblock",
    )
    require(
        set(block["abilities"]) == {"Str", "Dex", "Con", "Int", "Wis", "Cha"}
        and all(
            len(row) == 3 and row[1] == (row[0] - 10) // 2
            for row in block["abilities"].values()
        ),
        "ability data",
    )
    if "base_slot" in block:
        require(
            block["ac_add_slot"]
            and block["pb_caster"]
            and block["share_one"]
            and block["understands_caster"]
            and strings(block["shareable_resistances"])
            and "burst" in block,
            "unsupported scaling",
        )
        for field in ("base_slot", "base_hp", "base_ac", "hp_per_higher_slot"):
            count(block[field])
    else:
        for field in ("hp", "ac", "pb"):
            count(block[field])
    return dict(**block, actions=actions, natural=attacks(r))


def lower(r, p, root, m, fields):
    if "creation" not in m:
        return
    reach = extent(root)
    mode = take(m, "creation")
    require(
        not root.get("mechanics") and mode in ("remains", "manifest"), "entity header"
    )
    out = dict(range=reach, mode=mode)
    owner = fields["creation"]
    bodies = [
        k
        for k in sorted(r.links(owner, "uses_concept"))
        if "body" in r.g.nodes[k].get("mechanics", {})
    ]
    forms = [form(r, k) for k in bodies]
    if forms:
        out["forms"] = {f["body"]: f for f in forms}
        require(len(out["forms"]) == len(forms), "ambiguous template")
    if mode == "remains":
        require(not p.get("duration"), "creation lifetime")
        fixed(
            m,
            animate_remains=True,
            distinct_sources_required=True,
            casting_range_feet=reach,
            base_slot=p["level"],
            requires_created_and_controlled=True,
            must_finish_before_expiry=True,
            reassertion_instead_of_animation=True,
            needs_same_command_for_group=True,
            own_turn_only=True,
            persist_until_complete=True,
        )
        outcomes = take(m, "outcomes")
        require(
            set(outcomes.values()) == set(out.get("forms", {})) and outcomes,
            "form branches",
        )
        r.node("combat_round_duration")
        hours = count(take(m, "hours"))
        rounds = (
            hours
            * 3600
            // count(r.mechanics("combat_round_duration")["approx_seconds"])
        )
        out.update(
            sizes=strings(take(m, "corpse_sizes")),
            type=take(m, "corpse_type"),
            outcomes=outcomes,
            create=count(take(m, "base_creations")),
            renew=count(take(m, "base_renewals")),
            authority=rounds,
            extra=count(take(m, "extra_creatures_per_slot")),
            base=p["level"],
        )
        out["command"] = dict(
            distance=count(take(m, "range_feet")),
            cost=take(m, "cost"),
            medium=take(m, "channel_order"),
            idle=take(m, "no_order_action"),
            movement=take(m, "no_order_movement"),
            persistent=True,
        )
    elif forms:
        require(
            p.get("duration")
            and len(forms) == 1
            and p["level"] == forms[0]["base_slot"],
            "scaling",
        )
        fixed(
            m,
            summon_creature=True,
            command_requires_action=False,
            initiative_count="casters",
            ally=True,
            verbal=True,
            slot_scaling=True,
            requires_visible_unoccupied=True,
            disappear_at_zero=True,
            turn="immediately_after_caster",
        )
        out.update(
            visible_space=True,
            allied=True,
            after_caster=True,
            zero_removes=True,
            focus_gp=count(take(m, "minimum_focus_gp")),
        )
        require(str(out["focus_gp"]) + "+ GP" in root["components"], "unpriced focus")
        out["command"] = dict(
            medium="verbal",
            idle=take(m, "default_action"),
            movement=take(m, "default_movement"),
            persistent=False,
        )
    else:
        require(p.get("duration"), "unsupported manifestation")
        fixed(m, form="force")
        if "floating_carrier" in m:
            fixed(
                m,
                floating_carrier=True,
                range_feet=reach,
                requires_visible_unoccupied=True,
                overload_drops=True,
            )
            out.update(
                visible_space=True,
                carrier=dict(
                    height=count(take(m, "height_feet")),
                    diameter=count(take(m, "diameter_feet")),
                    thickness=count(take(m, "thickness_inches")),
                    capacity=count(take(m, "capacity_pounds")),
                    follow=count(take(m, "follows_above_feet")),
                    stop=count(take(m, "blocked_elevation_change_feet")),
                    limit=count(take(m, "ends_above_feet")),
                ),
            )
        elif "movable_hand" in m:
            fixed(
                m,
                movable_hand=True,
                initial_use=True,
                vanishes_on_recast=True,
                duration_seconds=p["duration"]["rounds"] * 6,
                later_turn_action="Magic",
            )
            out.update(
                recast=True,
                task=dict(
                    cost="Action",
                    action="Magic",
                    tasks=strings(take(m, "supported_tasks")),
                    denied=strings(take(m, "forbidden_actions")),
                    capacity=count(take(m, "maximum_carry_pounds")),
                    distance=count(take(m, "maximum_distance_feet")),
                    move=count(take(m, "maximum_move_feet")),
                    initial=True,
                ),
            )
        else:
            fixed(
                m,
                summon_servant=True,
                ground_unoccupied=True,
                attack=False,
                zero_ends=True,
                persist_until_complete=True,
                channel_order="mental",
                task_kind="simple_human",
            )
            out.update(
                ground=True,
                zero_ends=True,
                object=dict(
                    ac=count(take(m, "ac")),
                    hp=count(take(m, "hp")),
                    strength=count(take(m, "strength")),
                    size=take(m, "size"),
                    invisible=take(m, "invisible"),
                ),
                task=dict(
                    cost=take(m, "order_cost"),
                    distance=count(take(m, "max_command_distance_ft")),
                    move=count(take(m, "move_feet")),
                    mental=True,
                ),
            )
    return dict(creation=out)
