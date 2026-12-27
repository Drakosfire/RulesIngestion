"""Diagnostic Gold edits. Never return program fragments as complete spells."""

from copy import deepcopy
from pathlib import Path
from semantic_lifting.candidates import indexed
from semantic_lifting.reviewed import require, canonical

HERE = Path(__file__).resolve().parent
FIRE = "spell_incendiary_cloud"
POISON = "spell_cloudkill"
MOON = "spell_moonbeam"
CLOUDS = {FIRE: "damage", POISON: "save"}
SAVE_LINKS = dict(
    resolution="saving_throw",
    amount="damage_roll",
    success_policy="save_damage_half",
    distribution="save_damage_shared",
)
CROSSING = "area_enters_space"


def inventory(g, held):
    """Force a reader probe without reassigning any native role or consequence."""
    view = indexed(g)
    changed = {}
    for key in sorted(held):
        ids = sorted(view.links(key, "has_rule"))
        require(ids, "missing owners")
        for o in ids:
            node = g.nodes[o]
            s = node.setdefault("semantics", {})
            require(not {"area_fields", "occurrence"} & s.keys(), "already qualified")
            s["area_fields"] = sorted(node.get("mechanics", {}))
        changed[key] = ids
    return changed


def edge(g, owner, relation, obj, **kw):
    require(
        owner in g.nodes and (obj in g.nodes or obj in g.evidence), "missing reference"
    )
    item = dict(subject=owner, predicate=relation, object=obj, **kw)
    require(item not in g.edges, "duplicate edge")
    g.edges.append(item)


def qualify(g, key, owner, role, facts, links=None):
    require(owner in g.links(key, "has_rule"), "foreign owner")
    require(g.links(owner, "supported_by") & g.evidence.keys(), "uncited")
    node = g.nodes[owner]
    fields = node.setdefault("mechanics", {})
    require(not fields.keys() & facts.keys(), "overwritten field")
    fields.update(facts)
    meta = node["semantics"]
    require("area_fields" not in meta and "occurrence" not in meta, "qualified")
    meta.update(area_fields=sorted(fields), occurrence=role)
    for name, target in (links or {}).items():
        require(not g.links(owner, "uses_concept", name), "duplicate role")
        edge(g, owner, "uses_concept", target, role=name)


def detach(g, o):
    # Only for the diagnostic omissions or a coalesced growth rule.
    del g.nodes[o]
    g.edges[:] = [e for e in g.edges if o not in (e["subject"], e["object"])]


def replace(m, name, expected, **fields):
    require(
        name in m and canonical(m.pop(name)) == canonical(expected), "changed " + name
    )
    require(not fields.keys() & m.keys(), "collision")
    m.update(fields)


def cloud(g, key, arm):
    """Normalize equivalent vocabulary. Keep every event in the whole arm."""
    require(arm in ("whole", "crossing", "stationary"), "arm")
    a, d, m = [key + "_" + x for x in ("area", CLOUDS[key], "movement")]
    area = g.nodes[a]["mechanics"]
    hit = g.nodes[d]["mechanics"]
    movement = g.nodes[m]["mechanics"]
    links = SAVE_LINKS.copy()
    if key == POISON:
        require(
            g.nodes[key]["range"] == "120 feet"
            and g.nodes[key].pop("mechanics") == {"range_feet": 120},
            "origin",
        )
        replace(area, "obscured", "Heavily Obscured", obscurement="Heavily Obscured")
        replace(
            area, "ends_if_dispersed_by_strong_wind", True, strong_wind_disperses=True
        )
        replace(hit, "type", "Poison", damage_type="Poison")
        replace(hit, "base_d8", 5, base_dice=5, die_sides=8)
        replace(hit, "maximum_saves_per_creature_per_turn", 1, maximum_saves_per_turn=1)
        replace(
            hit,
            "events",
            [
                "initial_in_sphere",
                "sphere_moves_into_space",
                "creature_enters",
                "creature_ends_turn_inside",
            ],
        )
        # The frozen reader takes a growth policy on an exposure. Co-locate
        # that one policy, carrying its distinct support with it.
        up = key + "_upcast"
        require(
            g.concept(d, "higher_slot_damage") == up
            and g.nodes[up]["mechanics"] == {"additional_d8_per_slot": 1}
            and g.nodes[key]["level"] == 5,
            "growth",
        )
        require(
            g.links(up, "uses_concept") == {key, "spell_higher_slot_level"},
            "growth context",
        )
        refs = g.links(up, "supported_by")
        require(refs and refs <= g.evidence.keys(), "growth support")
        for ref in sorted(refs):
            edge(g, d, "supported_by", ref)
        detach(g, up)
        links["scaling"] = "spell_higher_slot_level"
        growth = dict(base_slot=5, extra_dice_per_slot=1)
        require(
            movement
            == dict(event="caster_turn_start", direction="away_from_caster", feet=10),
            "direction",
        )
        choice = {}
    else:
        replace(area, "visibility", "Heavily Obscured", obscurement="Heavily Obscured")
        replace(hit, "dice", 10, base_dice=10)
        replace(
            hit,
            "triggers",
            ["appears_around", "moves_into_space", "enters", "ends_own_turn_inside"],
        )
        growth = dict(fixed_damage=True)
        require(
            movement
            == dict(
                event="start_of_caster_turn",
                relative_direction="away_from_caster",
                feet=10,
            ),
            "direction",
        )
        choice = dict(direction_chosen=True)
    events = ["appears_around", CROSSING, "enters", "ends_own_turn_inside"]
    if arm == "whole":
        qualify(g, key, m, "movement", choice)
    else:
        detach(g, m)
        require(hit.pop("moving_cloud") is True, "movement marker")
        if arm == "stationary":
            events.remove(CROSSING)
    qualify(g, key, a, "boundary", dict(shape="sphere"))
    qualify(g, key, d, "exposure", dict(events=events, **growth), links)


def detail(g, units, bindings):
    for key in CLOUDS:
        cloud(g, key, "whole")
    for key in ("spell_web", "spell_wind_wall", "spell_wall_of_ice"):
        for suffix, (role, facts) in bindings[key].items():
            o = key + "_" + suffix
            links = {}
            if key == "spell_web" and suffix == "area":
                links["check_policy"] = "light_obscured_perception"
            qualify(g, key, o, role, deepcopy(facts), links)
    # A page-only locator points past the cylinder text. Bind the existing
    # spell unit that actually carries the geometry and movement permission.
    a = MOON + "_area"
    (locator,) = g.links(a, "supported_by")
    source = "555a629c9e0855969521e858dc5ecddb6085b6a0703df9a71dae70bfd86b1eb8"
    require(source in units and source in g.links(MOON, "supported_by"), "missing unit")
    require(
        locator.startswith("pdf:")
        and ":151:" in locator
        and g.evidence[source]["pdf_page"] == 150,
        "page",
    )
    g.edges.remove(dict(subject=a, predicate="supported_by", object=locator))
    edge(g, a, "supported_by", source)
    qualify(
        g,
        MOON,
        a,
        "boundary",
        dict(
            shape="cylinder",
            radius_feet=5,
            height_feet=40,
            light="Dim Light",
            move_action="Magic",
            max_move_feet=60,
        ),
    )
    qualify(g, MOON, MOON + "_save", "exposure", {}, SAVE_LINKS)
    qualify(g, MOON, MOON + "_upcast", "growth", {})
    keys = set(CLOUDS) | {MOON, "spell_web", "spell_wind_wall", "spell_wall_of_ice"}
    require(
        all(
            "area_fields" in g.nodes[o]["semantics"]
            for k in keys
            for o in g.links(k, "has_rule")
        ),
        "partial treatment",
    )
    return keys


def intervention(g, units, held, arm, bindings):
    if arm == "inventory":
        changed = set(inventory(g, held))
    elif arm == "whole":
        changed = detail(g, units, bindings)
    else:
        changed = set(CLOUDS)
        for k in CLOUDS:
            cloud(g, k, arm)
    require(changed <= held, "unrelated root")
    return changed
