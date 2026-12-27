"""Diagnostic revisions only. Never promote a projection missing an obligation."""

import re
from pathlib import Path
from semantic_lifting.candidates import indexed
from semantic_lifting.common_terms import with_locations
from semantic_lifting import areas, exposures
from semantic_lifting.damage import Damage
from semantic_lifting.reviewed import require, Review
from ...held.overlay import proposals, fact
from ..overlay import apply

HERE = Path(__file__).resolve().parent
CONTROL = "spell_insect_plague"


def withdraw(g, held):
    view = indexed(g)
    original = proposals()
    changes = {}
    for k in sorted(held):
        item = original[k]
        o = item["owner"]
        name, value = fact(item["fact"])
        node = g.nodes[o]
        field = "semantics" if name in ("on_failure", "repeat_damage") else "mechanics"
        require(
            o in view.links(k, "has_rule")
            and view.links(o, "supported_by")
            and node[field][name] == value,
            "unmatched proposal " + k,
        )
        changes[k] = [o, field, name, node[field].pop(name)]
        if not node[field]:
            del node[field]
    return changes


def restore(g, edits):
    for o, field, key, value in edits.values():
        target = g.nodes[o].setdefault(field, {})
        require(key not in target, "restore collision")
        target[key] = value


def screen(g, held):
    # Necessary conditions for the current additive overlay, never a compiler.
    view = indexed(g)
    allowed = set(
        """shape create_wall max_ring_diameter_feet max_straight_length_feet
        height_feet thickness_feet requires_visible_ground solid_surface blocks_sight
        ring_height_feet fixed_ring_diameter variable_ring_height base_slot_level
        dice_per_extra_level events movement_triggers frequency base_dice die_sides
        damage_type damage_divisor_on_success save_ability automatic feet_per_foot
        damage_side_reach_ft choose_side""".split()
    )
    result = {}
    for k in sorted(held):
        owners = view.links(k, "has_rule")
        nodes = [g.nodes[o] for o in owners]
        require(nodes, "missing owners")
        if not all(n.get("semantics") == {"recipient": "area"} for n in nodes):
            stop = "other or additional roles"
        elif len(nodes) < 2:
            stop = "single owner"
        elif (
            not re.fullmatch(r"[1-9]\d* feet", g.nodes[k].get("range", ""))
            or "GP" in g.nodes[k]["components"].upper()
            or "mechanics" in g.nodes[k]
        ):
            stop = "origin or root fields"
        elif any(set(n.get("mechanics", {})) - allowed for n in nodes):
            stop = "additional owner fields"
        else:
            stop = "review required"
        result[k] = stop
    return result


def bind(g, data):
    view = indexed(g)
    records = {}
    for k, entries in data.items():
        require(
            {k + "_" + suffix for suffix in entries} == view.links(k, "has_rule"),
            "partial owner set",
        )
        for suffix, (role, facts) in entries.items():
            o = k + "_" + suffix
            node = g.nodes[o]
            roles = node["semantics"]
            # A sphere delivered per recipient is an area whose saves are per actor.
            if roles in ({"audience": "recipient"}, {"delivery": "sphere"}):
                require(
                    entries["area"][1]["shape"] == "sphere"
                    and any(
                        v[1].get("frequency") == "per_creature_turn"
                        for v in entries.values()
                    ),
                    "delivery",
                )
                node["semantics"] = {"recipient": "area"}
            links = {}
            if "damage_divisor_on_success" in facts:
                links.update(
                    resolution="saving_throw",
                    amount="damage_roll",
                    success_policy="save_damage_half",
                    distribution="save_damage_shared",
                )
            if (
                "base_slot_level" in facts
                or suffix == "upcast"
                and k == "spell_wall_of_ice"
            ):
                links["scaling"] = "spell_higher_slot_level"
            records[o] = dict(
                role=role,
                sources=sorted(view.links(o, "supported_by")),
                facts=dict(facts),
                links=links,
            )
    # Translate aliases on the primary without losing growth or the once limit.
    a, d = CONTROL + "_area", CONTROL + "_damage"
    old = g.nodes[a]["mechanics"]
    require(
        old.pop("properties")
        == [records[a]["facts"][k] for k in ("obscurement", "terrain")],
        "properties",
    )
    m = g.nodes[d]["mechanics"]
    for old_name, new_name in (
        ("save", "save_ability"),
        ("success_divisor", "damage_divisor_on_success"),
        ("base_slot", "base_slot_level"),
        ("extra_dice_per_slot", "dice_per_extra_level"),
    ):
        require(m.pop(old_name) == records[d]["facts"][new_name], "alias mismatch")
    require(
        m.pop("maximum_saves_per_turn") == 1
        and m.pop("persistent_zone") is True
        and m.pop("save_triggers")
        == ["appears_around", "first_entry", "ends_own_turn_inside"],
        "schedule",
    )
    apply(g, records)
    return records


def components(g):
    """Call the original readers on actual subsets. Never construct an action here."""
    r = Damage(indexed(with_locations(g)), {})
    a, d = CONTROL + "_area", CONTROL + "_damage"
    area = dict(r.mechanics(a))
    refs = r.links(a, "uses_concept")
    require(
        area.pop("range_feet") == 300 and r.node(CONTROL)["range"] == "300 feet",
        "range",
    )
    level = r.node(CONTROL)["level"]
    sphere = areas.geometry(area, level)
    light = {"obscurement": area.pop("obscurement")}
    terrain = areas.passive(r, area, refs)
    require(not area and "lightly_obscured" in refs, "properties")
    try:
        areas.passive(r, light, refs)
    except Review as e:
        refusal = str(e)
    else:
        raise AssertionError("obscuration changed")
    damage = dict(r.mechanics(d))
    growth = dict(
        base_slot=damage.pop("base_slot_level"),
        extra_dice_per_slot=damage.pop("dice_per_extra_level"),
    )
    step = exposures.exposure(r, d, damage, growth, level, {})
    require(
        step
        == dict(
            when=["end", "first_entry", "initial"],
            once=True,
            ability="Constitution",
            shared=True,
            divisor=2,
            pool=dict(
                kind="Piercing",
                count=4,
                sides=10,
                growth=dict(basis="slot", base=5, increment=1),
            ),
        )
        and sphere == dict(kind="sphere", radius=20, visible=False)
        and terrain == dict(terrain=1)
        and refusal == "obscurement",
        "unexpected fragments",
    )
    return dict(shape=sphere, terrain=terrain, step=step, light=refusal)
