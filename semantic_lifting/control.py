"""Compile subject eligibility, behavior and release from independent cited owners."""

import re
from semantic_lifting.communication import fixed
from semantic_lifting.disclosure import count, strings
from semantic_lifting.interaction import extent
from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import take


def tiers(level, values, unit, partial=False):
    require(isinstance(values, dict) and values, "duration table")
    known = {}
    for k, v in values.items():
        require(k in {str(i) for i in range(level + int(partial), 10)}, "slot column")
        known[k] = None if v is None else count(v) * unit
        require(known[k] is None or known[k] < 2**32, "duration overflow")
    require(partial or len(known) == 10 - level, "missing slot")
    return known


def delegated(r, owner):
    # Several existing role spellings lead to a single shared command owner.
    links = r.links(owner, "uses_concept")
    origins = [
        x for x in links if "command_turn" in r.g.nodes.get(x, {}).get("mechanics", {})
    ]
    require(len(origins) == 1, "missing command relationship")
    shared = origins[0]
    m = r.mechanics(shared)
    require(
        m
        == dict(
            command_turn="caster",
            command_uses_action=False,
            idle_focus="self_protection",
            obey_turn="target",
            same_plane_required_for_link=True,
        ),
        "command clock",
    )
    reaction = r.mechanics(
        r.concept(shared, "target_reaction_requires_caster_reaction")
    )
    require(
        reaction == dict(caster_cost="Reaction", target_action="Reaction"),
        "delegated reaction",
    )
    return dict(**m, **reaction)


def charm(r, owner):
    source = r.concept(owner, "failed_save_condition")
    r.node(source)
    effect = r.mechanics(r.concept(source, "condition_definition"))
    require(
        effect
        == dict(
            blocks_attack=True,
            blocks_damaging_target=True,
            blocks_magical_target=True,
            social_advantage=True,
            target_rule="glossary_target",
        ),
        "condition consequences",
    )
    return effect


def behavior_table(m):
    fixed(
        m,
        random_behavior=True,
        roll_at="turn_start",
        repeat_timing="end_target_turn",
        repeat_success_ends_on_target=True,
    )
    rows = take(m, "rows")
    sides = count(take(m, "die_sides"))
    cursor = 1
    for row in rows:
        require(
            row.keys() == {"min", "max", "behavior"}
            and row["min"] == cursor
            and row["min"] <= row["max"] <= sides
            and row["behavior"]
            in {
                "all_movement_random_direction",
                "no_move_no_action",
                "no_move_random_melee_if_available",
                "target_chooses",
            },
            "behavior interval",
        )
        cursor = row["max"] + 1
    require(cursor == sides + 1, "incomplete behavior table")
    return dict(
        rows=rows,
        sides=sides,
        directions=strings(take(m, "directions")),
        blocked=strings(take(m, "prohibited_actions")),
        radius=count(take(m, "base_radius_feet")),
        base=count(take(m, "base_slot")),
        growth=count(take(m, "additional_radius_per_slot_feet")),
    )


def lower(r, p, root, m, owners):
    if (
        not {
            "obey_command",
            "compel_course",
            "direction_action",
            "random_behavior",
            "advantage_if_fighting_caster_side",
        }
        & m.keys()
    ):
        return None
    level = p["level"]
    distance = extent(root)
    header = dict(root.get("mechanics", {}))
    require(header.pop("range_feet", distance) == distance, "range mismatch")
    save = next((k for k in ["save", "save_ability"] if k in m), None)
    require(
        save and "saving_throw" in r.links(owners[save], "uses_concept"),
        "unverified save",
    )
    r.node("saving_throw")
    rule = dict(
        range=distance, save=take(m, "save", "save_ability"), limit=1, visible=True
    )
    if "obey_command" in m:
        fixed(
            m,
            obey_command=True,
            requires_visible=True,
            timing="target_next_turn",
            distinct_targets_required=True,
            base_slot=level,
        )
        rule.update(
            limit=count(take(m, "base_targets")),
            extra=count(take(m, "additional_targets_per_slot")),
            base=level,
        )
        options = {}
        for k in ("approach", "flee", "drop", "grovel", "halt"):
            require(
                owners.get(k)
                == r.concept(owners["obey_command"], "choose_one_command"),
                "unbound choice",
            )
            options[k] = take(m, k)
        require(
            options["approach"]
            == dict(route="shortest_most_direct", ends_turn_if_moves_within_feet=5)
            and options["flee"] == dict(movement="away_fastest_available")
            and options["drop"] == dict(drops_held_items=True, ends_turn=True)
            and options["grovel"] == dict(condition="Prone", ends_turn=True)
            and options["halt"] == dict(action=False, bonus_action=False, moves=False),
            "unsupported choice",
        )
        r.node("prone")
        rule["next_turn"] = options
    elif "random_behavior" in m:
        rule.update(table=behavior_table(m), limit=None, visible=False)
    else:
        cond = next(
            (
                k
                for k in ["failed_condition", "failure_condition", "condition"]
                if k in m
            ),
            None,
        )
        require(cond and take(m, cond) == "Charmed", "missing failed condition")
        rule.update(condition="Charmed", restrictions=charm(r, owners[cond]))
        if "direction_action" in m:
            fixed(
                m,
                requires_choice_and_visibility=True,
                direction_action="Bonus Action",
                direction_scope="horizontal",
                move_timing="target_next_turn",
                movement="as_much_as_possible",
                repeat_timing="after_moving",
                route="safest",
            )
            rule.update(direction="Bonus Action", limit=None)
        elif "advantage_if_fighting_caster_side" in m:
            fixed(
                m,
                advantage_if_fighting_caster_side=True,
                repeat_on_damage=True,
                repeat_success_ends_on_target=True,
                target_visible=True,
            )
            require(
                header.pop("base_duration_minutes", 0) * 10 == p["duration"]["rounds"],
                "initial duration",
            )
            rule.update(
                category=take(m, "target"),
                authority=delegated(r, owners[cond]),
                retry="damage",
                tiers=tiers(
                    level, take(m, "duration_minutes_by_minimum_slot"), 10, True
                ),
            )
        elif "daily_limit" in m:
            fixed(
                m,
                compel_course=True,
                range_feet=distance,
                requires_visible=True,
                incomprehension_automatically_succeeds=True,
                certain_death_command_ends=True,
                daily_limit=1,
            )
            ends = r.links(
                owners["ending_spells"], "uses_concept", "spell_ending_option"
            )
            require(
                len(ends) == len(set(strings(take(m, "ending_spells"))))
                and all(r.g.nodes[e].get("kind") == "Spell" for e in ends),
                "release identities",
            )
            parts = re.fullmatch(
                r"([1-9][0-9]*)d(4|6|8|10|12) ([A-Za-z]+)", take(m, "damage")
            )
            require(parts, "penalty")
            rule.update(
                penalty=dict(count=int(parts[1]), sides=int(parts[2]), kind=parts[3]),
                ending=sorted(ends),
                tiers=tiers(level, take(m, "durations_days"), 14400),
            )
        else:
            fixed(
                m,
                compel_course=True,
                range_feet=distance,
                activity_requirements=[
                    "sounds_achievable",
                    "no_obvious_damage_to_targets_or_allies",
                ],
                target_requirements=["visible", "can_hear", "understands"],
                completion_ends_for_target=True,
                pursuit="best_of_ability",
            )
            rule.update(
                words=count(take(m, "maximum_words")),
                limit=count(take(m, "maximum_targets")),
                breakers=strings(
                    take(m, "damage_ending_sources", "damage_ends_for_target_sources")
                ),
            )
            if "days_by_slot" in m:
                rule.update(tiers=tiers(level, take(m, "days_by_slot"), 14400))
    require(not header and ("duration" in p) != ("next_turn" in rule), "control header")
    return dict(constraint=rule)
