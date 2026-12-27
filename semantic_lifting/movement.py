"""Movement permissions, travel methods and endpoint consequences are separate terms."""

from semantic_lifting.communication import fixed
from semantic_lifting.disclosure import count, strings
from semantic_lifting.interaction import extent
from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import take


def recipients(p, root, m):
    fixed(m, requires_willing=True)
    if root["range"] == "Touch":
        fixed(m, requires_touch=True, base_slot=p["level"])
        return dict(
            touch=True,
            targets=count(take(m, "base_targets")),
            growth=count(take(m, "extra_targets_per_slot")),
        )
    return dict(range=extent(root), targets=count(take(m, "base_targets")), growth=0)


def travel(r, root, m):
    movement = r.mechanics("glossary_teleport_movement")
    equipment = r.mechanics("glossary_teleport_equipment")
    require(
        movement
        == dict(
            expends_movement_by_default=False,
            provokes_opportunity_attack=False,
            traverses_intervening_spaces=False,
        )
        and equipment
        == dict(
            equipment_accompanies=True, touched_creature_accompanies_by_default=False
        ),
        "teleport defaults",
    )
    term = dict(
        crosses=movement["traverses_intervening_spaces"],
        equipment=equipment["equipment_accompanies"],
        provokes=movement["provokes_opportunity_attack"],
        cost=0,
    )
    if "sanctuary_return" in m:
        fixed(
            m,
            sanctuary_return=True,
            requires_willing=True,
            designate_at_site=True,
            arrival="nearest_unoccupied",
            companion_range_ft=extent(root),
        )
        term.update(
            sanctuary=True,
            companions=count(take(m, "maximum_companions")),
            near=extent(root),
        )
    elif "planar_transport" in m:
        fixed(
            m,
            planar_transport=True,
            requires_other_plane=True,
            linked_hands=True,
            requires_willing=True,
            known_circle_small_arrival="closest_unoccupied_spaces_next_to_circle",
            arrival_owner="GM",
        )
        gp = count(take(m, "attuned_gp"))
        require(
            root["range"] == "Touch" and str(gp) + "+ GP" in root["components"],
            "planar focus",
        )
        term.update(plane=True, gp=gp, companions=count(take(m, "maximum_companions")))
    else:
        fixed(m, teleport=True)
        if "selection_modes" in m:
            fixed(
                m,
                teleport_fails=True,
                requires_willing=True,
                damage_scope="all_travelers",
            )
            import re

            dice = re.fullmatch(
                r"([1-9][0-9]*)d(4|6|8|10|12) ([A-Za-z]+)", take(m, "damage")
            )
            require(dice, "collision dice")
            term.update(
                range=extent(root),
                selection=strings(take(m, "selection_modes")),
                companions=count(take(m, "maximum_companions")),
                near=count(take(m, "initial_distance_feet")),
                arrival=count(take(m, "arrival_distance_feet")),
                blocked=strings(take(m, "blocking_arrivals")),
                collision=dict(count=int(dice[1]), sides=int(dice[2]), kind=dice[3]),
            )
        else:
            fixed(m, requires_sight=True, requires_unoccupied=True)
            require(root["range"] == "Self", "self destination")
            term.update(
                visible=True, unoccupied=True, range=count(take(m, "maximum_feet"))
            )
    return term


def lower(r, p, root, m, owners):
    out = {}
    if {
        "fly_speed_feet",
        "grant_climb_speed",
        "modify_jump",
        "breathe_water",
        "walk_on_liquid",
    } & m.keys():
        out["recipients"] = recipients(p, root, m)
    if "fly_speed_feet" in m:
        fixed(m, hover=True, fall_unless_prevented=True)
        out["mode"] = dict(
            kind="fly", feet=count(take(m, "fly_speed_feet")), hover=True, fall=True
        )
    if "grant_climb_speed" in m:
        fixed(
            m,
            grant_climb_speed=True,
            climb_speed_source="speed",
            hands_free=True,
            ceilings=True,
        )
        out["mode"] = dict(kind="climb", derived=True, hands_free=True, ceilings=True)
    if "modify_jump" in m:
        fixed(m, modify_jump=True, maximum_uses_per_own_turn=1)
        out["jump"] = dict(
            maximum=count(take(m, "maximum_jump_feet")),
            cost=count(take(m, "movement_cost_feet")),
        )
    if "breathe_water" in m:
        fixed(m, breathe_water=True, retain_respiration=True)
        out["respiration"] = dict(add="water", replace=False)
    if "walk_on_liquid" in m:
        fixed(
            m,
            walk_on_liquid=True,
            voluntary_crossing_uses_bonus_action=True,
            falls_pass=True,
            heat_unchanged=True,
        )
        out["surface"] = dict(cross="Bonus Action", fall=True, heat=True)
    if "grant_dash" in m:
        fixed(m, grant_dash=True, dash_action="Dash", repeat_cost="Bonus Action")
        r.node(r.concept(owners["grant_dash"], "immediate_and_bonus_action_dash"))
        require(
            r.mechanics("glossary_dash")["duration"] == "current_turn", "dash clock"
        )
        out["dash"] = dict(immediate=True, repeat="Bonus Action")
    if "plant_portal" in m:
        fixed(
            m,
            plant_portal=True,
            minimum_size="Large",
            inanimate=True,
            known_endpoint=True,
            same_plane=True,
        )
        out["passage"] = dict(
            range=extent(root), cost=count(take(m, "entry_feet")), medium="plant"
        )
    if {"teleport", "sanctuary_return", "planar_transport"} & m.keys():
        out.update(travel=travel(r, root, m), immediate="relocate")
    if "maze_escape" in m:
        fixed(
            m,
            maze_escape=True,
            range_feet=extent(root),
            requires_visibility=True,
            return_occupied="nearest_unoccupied_space",
            return_open="original_space",
            action="Study",
            check="Intelligence (Investigation)",
        )
        out["removal"] = dict(
            range=extent(root),
            dc=count(take(m, "dc")),
            action="Study",
            check="Intelligence (Investigation)",
            space="demiplane",
        )
    if "reaction_movement" in m:
        fixed(
            m,
            reaction_movement=True,
            visible_required=True,
            failure_action="Reaction",
            failure_movement="safest_route_away",
        )
        r.node(r.concept(owners["reaction_movement"], "forced_movement_if_available"))
        out.update(
            compel=dict(
                range=extent(root),
                ability=take(m, "save"),
                count=count(take(m, "base_d6")),
                growth=count(take(m, "additional_d6_per_slot")),
                base=p["level"],
                sides=6,
                kind=take(m, "type"),
                divisor=count(take(m, "success_divisor")),
            ),
            immediate="reaction_move",
        )
    if not out:
        return None
    require(
        not root.get("mechanics") or root["mechanics"] == dict(range_feet=extent(root)),
        "other movement header",
    )
    require(("duration" in p) != ("immediate" in out), "travel clock")
    return out
