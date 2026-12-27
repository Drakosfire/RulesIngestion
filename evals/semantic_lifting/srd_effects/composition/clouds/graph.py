"""Qualify existing movement owners without removing any occurrences."""

from semantic_lifting.reviewed import require
from ..area_composition.transfer.graph import cloud, edge, CROSSING


def attach(g, boundary, motion, exposure):
    for node in (boundary, motion, exposure):
        require(g.links(node, "supported_by") & g.evidence.keys(), "uncited rule")
    require(
        {motion, exposure} <= g.links(boundary, "uses_concept"), "missing native link"
    )
    rule = g.nodes[motion]
    m = rule["mechanics"]
    timing = m.pop("event")
    require(timing in ("start_of_caster_turn", "caster_turn_start"), "timing")
    aliases = set(m) & {"direction", "relative_direction"}
    require(len(aliases) == 1, "direction")
    direction = m.pop(aliases.pop())
    chosen = m.pop("direction_chosen", False)
    require(type(chosen) is bool and set(m) == {"feet"}, "motion terms")
    m.update(event="caster_turn_start", direction=direction, choice=chosen)
    rule["semantics"]["area_fields"] = sorted(m)
    damage = g.nodes[exposure]["mechanics"]
    require(
        CROSSING in damage["events"] and damage["moving_cloud"] is True,
        "source crossing",
    )
    damage["source_moves"] = damage.pop("moving_cloud")
    g.nodes[exposure]["semantics"]["area_fields"] = sorted(damage)
    for subject, role, obj in [
        (boundary, "motion_provider", motion),
        (motion, "range_policy", "spell_range_movable"),
        (exposure, "crossing_source", motion),
    ]:
        require(not g.links(subject, "uses_concept", role), "duplicate link")
        edge(g, subject, "uses_concept", obj, role=role)


def qualify(g, proposal):
    root = proposal["root"]
    owner = g.concept(proposal["boundary"], proposal["movement_link"])
    damage = g.concept(proposal["boundary"], proposal["damage_link"])
    require(
        {owner, damage, proposal["boundary"]} <= g.links(root, "has_rule"),
        "foreign rule",
    )
    cloud(g, root, "whole")
    attach(g, proposal["boundary"], owner, damage)
