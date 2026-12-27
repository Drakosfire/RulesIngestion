"""Offline linking of adjudicated rolls to independent consequence providers."""

import re
from semantic_lifting import attacks, compose
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, pool, positive, scaling
from semantic_lifting.next_attack import modifier
from semantic_lifting.reviewed import canonical, digest, require


def link(parts):
    ports = {}
    for name, term in parts:
        require(name not in ports, "duplicate provider")
        ports[name] = term
    require(
        ports.keys() <= {"attack", "save", "after", "repeat"}
        and ("attack" in ports or "save" in ports),
        "unbound producer",
    )
    paired = {"attack", "save"} <= ports.keys()
    require(
        ("after" in ports) == paired
        and (not paired or ports["after"] == "attack_resolved"),
        "ambiguous branch",
    )
    for name in ("attack", "save"):
        if name not in ports:
            continue
        branch = ports[name]
        require(
            "entry" in branch and any(k in branch for k in ("pool", "next", "grant")),
            "empty outcome",
        )
        require("recover" not in branch or "pool" in branch, "no allocated amount")
    if "repeat" in ports:
        require("attack" in ports and not paired, "ambiguous activation")
    return dict(sorted(ports.items()))


def recovery(r, e, fields):
    """The reference amount belongs to the allocation, never the roll."""
    cap = r.concept(e, "recovery_context")
    require(r.mechanics(cap) == dict(cap="maximum_hp", excess="lost"), "recovery cap")
    require(r.concept(e, "fraction_policy") == "fraction_round_down", "rounding")
    r.node("fraction_round_down")
    require(
        r.field(e, "recovery_recipient") == "caster"
        and r.field(e, "recovery_basis") == "damage_taken",
        "unknown receiver",
    )
    return dict(
        recipient="caster",
        basis="damage_taken",
        divisor=positive(fields.pop("healing_damage_divisor")),
        cap="maximum_hp",
    )


def activation(r, e, fields, life):
    require(
        life and life["concentration"] and fields.pop("repeat_action") == "Magic",
        "activation",
    )
    action = r.concept(e, "caster_turn_repeat_until_spell_ends")
    require(
        action == "magic_action"
        and r.field(e, "target_assignment") == "same_or_different",
        "repeat scope",
    )
    r.node(action)
    return dict(action="Magic", turn="caster", retarget=True)


def scaled_pool(r, e, fields, level):
    require(fields.pop("base_slot_level", None) == level and level > 0, "slot level")
    growth = dict(
        base_slot=level,
        extra_dice_per_slot=fields.pop("extra_dice_per_slot_level", None),
    )
    count = positive(fields.pop("base_dice", None))
    sides = positive(fields.pop("die_sides", None))
    require(
        sides >= 2 and "spell_higher_slot_level" in r.links(e, "uses_concept"),
        "pool growth",
    )
    return dict(
        count=1,
        dice=count,
        sides=sides,
        kind=r.field(e, "damage_type"),
        scale="dice",
        growth=scaling(
            level, growth, r.mechanics("spell_higher_slot_level"), count, sides
        ),
    )


def attack_terms(r, key, e, spec):
    level = spec["level"]
    fields = dict(r.mechanics(e))
    extra, consumers = {}, {}
    if "healing_damage_divisor" in fields:
        consumers["recover"] = recovery(r, e, fields)
    if "repeat_action" in fields:
        extra["repeat"] = activation(r, e, fields, spec["duration"])
    require(("repeat" in extra) == spec["concentration"], "unbound concentration")
    if "base_slot_level" in fields:
        q = scaled_pool(r, e, fields, level)
        require(not fields, "unconsumed pool")
    elif "next_attack" in fields:
        consumers["next"] = modifier(r, key, e, hit=True)
        count, sides = pool(fields)
        require(
            set(fields)
            == {
                f"base_d{sides}",
                f"extra_d{sides}_per_slot",
                "base_slot",
                "damage_type",
                "deadline",
                "next_attack",
                "range_feet",
            }
            and r.field(e, "attack_count") == 1,
            "modifier terms",
        )
        q = dict(
            count=1,
            dice=count,
            sides=sides,
            kind=fields["damage_type"],
            scale="dice",
            growth=scaling(
                level, fields, r.mechanics(r.concept(e, "slot_scaling")), count, sides
            ),
        )
    else:
        q = attacks.quantities(r, e, level)
        require(
            set(q) == {"count", "dice", "kind", "sides", "growth", "scale"},
            "unconsumed rider",
        )
        expected = (
            {
                "base_rays",
                "base_slot",
                "rays_per_higher_slot",
                "damage_dice_per_hit",
                "damage_type",
                "die_sides",
                "range_feet",
            }
            if level
            else {
                "range_feet",
                "targets",
                "hit_damage" if q["scale"] == "count" else "damage_type",
            }
        )
        require(set(fields) == expected, "unconsumed attack")
        if not level:
            require("creature" in fields["targets"], "subject")
            if "hit_damage" in fields:
                require(
                    fields["hit_damage"] == f"{q['dice']}d{q['sides']} {q['kind']}",
                    "conflicting hit",
                )
    if "range_feet" in fields:
        require(fields["range_feet"] == spec["feet"], "range conflict")
    return q, consumers, extra


def obligations(r, owner):
    """Reject extra consequences even if another provider already matched."""
    node = r.node(owner)
    allowed = {
        "id",
        "type",
        "claim",
        "mechanics",
        "attack_count",
        "die_sides",
        "damage_type",
        "damage_dice_per_hit",
        "target_assignment",
        "trigger",
        "attack_role",
        "semantics",
        "recovery_basis",
        "recovery_recipient",
    }
    require(node.keys() <= allowed, "unconsumed owner fields")
    links = [
        (v.get("role"), v["object"])
        for v in r.g.edges
        if v["subject"] == owner and v["predicate"] == "uses_concept"
    ]
    require(len(links) == len(set(links)), "duplicate link")
    for role, obj in links:
        if role:
            require((owner, "uses_concept", obj, role) in r.edges, "unconsumed role")
    if "recovery_basis" in node or "recovery_recipient" in node:
        require("healing_damage_divisor" in r.mechanics(owner), "orphan recovery")


def compose_attack(r, key, e, spec):
    owners = r.links(key, "has_rule")
    upgrade = r.links(e, "uses_concept", "cantrip_damage_scaling") | r.links(
        e, "uses_concept", "separate_beam_attacks"
    )
    require(owners == {e, *upgrade} and len(upgrade) <= 1, "unconsumed ownership")
    for owner in owners:
        require(
            key in r.links(owner, "uses_concept")
            and [
                a["subject"]
                for a in r.g.edges
                if a["object"] == owner and a["predicate"] == "has_rule"
            ]
            == [key],
            "ambiguous owner",
        )
    delivery = [
        k
        for k in ("ranged", "melee")
        if r.links(e, "uses_concept", k + "_spell_attack")
    ]
    require(len(delivery) == 1, "attack delivery")
    kind = delivery[0]
    a = r.concept(e, kind + "_spell_attack")
    r.node(a)
    if a == "attack_roll":
        a = r.concept(e, "spell_procedure")
    require(a == "glossary_spell_attack", "attack procedure")
    _, natural, critical = attacks.procedure(r, a)
    require({v["natural_roll"] for v in natural} == {1, 20}, "natural outcomes")
    require((kind == "melee") == (spec["feet"] is None), "delivery range")
    entry = dict(
        kind=kind, natural=natural, critical=positive(critical["dice_rolls_each"])
    )
    parts = []
    if "semantics" in r.node(e):
        steps = compose.combined_damage(
            r,
            e,
            r.field(e, "semantics"),
            r.mechanics(e),
            r.links(e, "uses_concept"),
            spec,
        )
        require(
            [v["op"] for v in steps] == ["attack", "damage", "save", "damage"]
            and steps[2]["recipients"] == "target_and_neighbors",
            "unsupported branch",
        )
        require(all(x in natural for x in steps[0]["natural"]), "natural disagreement")
        direct, save, burst = steps[1:]
        q = dict(
            count=1,
            dice=direct["count"],
            sides=direct["sides"],
            kind=direct["kind"],
            scale="dice",
            growth=dict(basis="fixed", base=spec["level"]),
        )
        consumers = {}
        parts.extend(
            [
                ("after", r.field(e, "semantics.save_after")),
                (
                    "save",
                    dict(
                        entry=dict(
                            ability=save["ability"],
                            subject=dict(kind="center", radius=save["radius"]),
                        ),
                        pool={
                            k: v for k, v in burst.items() if k not in ("op", "when")
                        },
                    ),
                ),
            ]
        )
    else:
        q, consumers, extra = attack_terms(r, key, e, spec)
        parts.extend(extra.items())
    require(
        q["kind"] in {row[0] for row in r.field("glossary_damage_types_table", "rows")},
        "damage type",
    )
    for owner in owners:
        obligations(r, owner)
    entry.update(count=q["count"])
    damage = dict(kind=q["kind"], count=q["dice"], sides=q["sides"])
    {"dice": damage, "count": entry}[q["scale"]]["growth"] = q["growth"]
    parts.append(("attack", dict(entry=entry, pool=damage, **consumers)))
    return link(parts)


def lower(g, key, units, *, components_only=False):
    r = Damage(g, {})
    if not g.links(key, "uses_concept", "attack_effect"):
        require(
            any(
                "delivery" in g.nodes[k].get("semantics", {})
                for k in g.links(key, "has_rule")
            ),
            "no linked entry",
        )
        row = compose.lower(g, key, units, components_only=components_only)
        spec = row["program"]
        require(spec["steps"][0]["op"] == "linked_save", "outside linked actions")
        ports = link([("save", spec["steps"][0]["ports"])])
        proof, edges = row["proof"], row["edges"]
    else:
        root = r.node(key)
        require(
            root.get("casting_time") == "Action"
            and root.get("components")
            and "mechanics" not in root,
            "attack header",
        )
        spec, _ = casting_terms(r, key)
        life = compose.lifetime(r, key, root, units)
        focus = bool(life and life["concentration"])
        require(
            focus == ("concentration" in r.links(key, "uses_concept")), "maintenance"
        )
        distance = root["range"]
        require(
            distance == "Self" or re.fullmatch("[1-9][0-9]* feet", distance), "range"
        )
        spec.update(
            window=None,
            components=root["components"],
            duration=life,
            concentration=focus,
            feet=None if distance == "Self" else int(distance.split()[0]),
            held=[],
        )
        ports = compose_attack(r, key, r.concept(key, "attack_effect"), spec)
        proof, edges = r.proof, sorted(r.edges)
    spec["steps"] = [dict(op="linked_action", ports=ports)]
    return dict(program=spec, proof=proof, edges=edges, sha256=digest(canonical(spec)))
