"""Recheck the frozen portfolio on both native graphs under the same compiler."""

import csv
import json
import os
import sys
from pathlib import Path

from mechanical_definitions.combat_export import GRAPH
from scripts import spell_projection as portfolio
from scripts.poison_projection import successor
from scripts.projection_probe import controls, indexed
from semantic_lifting import action_factory, attacks
from semantic_lifting.physical_bindings import bind
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.srd_program import Review, Slice
from semantic_lifting.temporary import extend as grants

DATA = portfolio.DATA.parent / "delayed_damage"


def paired(paths, output):
    raw = paths["archive"].read_bytes()
    root = paths["patch"].parent
    for name in portfolio.PATCHES:
        raw = portfolio.successor(
            raw, json.loads((root / f"srd-{name}.json").read_bytes())
        )
    raw = successor(raw, json.loads((root / "srd-poison-spray.json").read_bytes()))
    require(digest(raw) == GRAPH, "parent")
    raw = portfolio.successor(raw, json.loads(paths["ignition"].read_bytes()))
    require(
        digest(raw)
        == "0f7e059e9312edd9e7800a4f8a8974723b820e4281828724b4a74ca7747b1f6c",
        "revision 14",
    )
    for k in (
        "line",
        "restore",
        "group",
        "cover",
        "wave",
        "fixed_area",
        "hit_duration",
        "save_condition",
        "condition_hit",
        "temporary",
        "secondary",
        "lethal",
        "cleanse",
        "prevention",
        "type_save",
        "mixed_save",
        "component_pools",
        "next_attack",
    ):
        raw = portfolio.successor(raw, json.loads(paths[k].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    graph = bind(
        graph, meta, json.loads(paths["bindings"].read_bytes()), Path(os.environ["M32"])
    )
    prior = extend(indexed(graph), portfolio.discover(graph, meta))
    prior = grants(indexed(graph), conditions(indexed(graph), prior))
    raw = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    graph = bind(
        graph, meta, json.loads(paths["bindings"].read_bytes()), Path(os.environ["M32"])
    )
    found = portfolio.discover(graph, meta)
    opaque, omissions = controls(graph, meta, found)
    found = extend(indexed(graph), found)
    found = conditions(indexed(graph), found)
    found = grants(indexed(graph), found)
    prior_hashes = {
        k: digest(canonical(next(iter(routes.values())))) if routes else ""
        for k, (routes, _) in prior.items()
    }
    require(
        digest(canonical(prior_hashes))
        == "69504ef375b89e14bec0a185a72cf3885d2256d132ae6d34079e43b43cf02751",
        "revision 32 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    retained = sum(bool(routes) for routes, _ in prior.values())
    hit = "spell_acid_arrow"
    save = "spell_vitriolic_sphere"
    require(
        retained == 35 and changed == {hit, save}, "portfolio drift " + str(changed)
    )
    for key, family in [(hit, "attack"), (save, "damage")]:
        require(family in found[key][0], str(found[key][1]))
    a = found[hit][0]["attack"]["steps"][0]
    b = found[save][0]["damage"]["steps"][0]["damage"]
    for op, level, base, extra, later, trigger in [
        (a, 2, 4, 1, 2, "hit"),
        (b, 4, 10, 2, 5, "failed_save"),
    ]:
        growth = {"basis": "slot", "base": level, "increment": extra}
        require(
            op.get("dice", op.get("base")) == base
            and op["sides"] == 4
            and op.get("kind", op.get("damage_type")) == "Acid"
            and op["growth"] == growth
            and op.get("miss", op.get("success")) == {"kind": "floor", "divisor": 2},
            "initial",
        )
        require(
            op["delayed"]
            == dict(
                trigger=trigger,
                when="end_target_next_turn",
                base=later,
                sides=4,
                damage_type="Acid",
                growth=growth if op is a else {"basis": "fixed", "base": level},
                **({"critical": "ask_damage_dice_scope"} if op is a else {}),
            ),
            "later",
        )
    require(
        b["ability"] == "dexterity"
        and found[save][0]["damage"]["steps"][0]["radius"] == 20
        and a["count"] == 1,
        "scope",
    )
    negatives = exclusions(graph, hit, True) + exclusions(graph, save, False)
    output.update(
        graph=digest(raw),
        routes={
            key: digest(canonical(next(iter(routes.values())))) if routes else ""
            for key, (routes, _) in found.items()
        },
    )
    return {
        "spells": len(found),
        "opaque": opaque,
        "omissions": omissions,
        "gains": len(changed),
        "retained": retained,
        "consequence_negatives": negatives,
    }


def exclusions(g, key, hit):
    owner = next(i for i in g.links(key, "has_rule") if "trigger" in g.nodes[i])
    lower = attacks.lower if hit else action_factory.lower

    def reject(v):
        try:
            lower(indexed(v), key)
        except Review:
            return 1
        raise AssertionError("incomplete rule survived " + key)

    n = 0
    for subject in {key, *g.links(key, "has_rule")}:
        for ref in g.links(subject, "supported_by"):
            n += reject(
                Slice(
                    g.nodes, g.edges, {k: v for k, v in g.evidence.items() if k != ref}
                )
            )
        for edge in g.edges:
            if edge["subject"] != subject:
                continue
            if (
                subject == key
                and edge["predicate"]
                not in {"has_rule", "scales_damage_by", "deals_damage"}
                and edge.get("role") != "attack_effect"
            ):
                continue
            if edge["predicate"] == "supported_by":
                continue
            n += reject(Slice(g.nodes, [i for i in g.edges if i != edge], g.evidence))
        if subject == key:
            continue
        original = g.nodes[subject]
        for field in set(original) - {"id", "claim", "type"}:
            n += reject(
                Slice(
                    {
                        **g.nodes,
                        subject: {k: v for k, v in original.items() if k != field},
                    },
                    g.edges,
                    g.evidence,
                )
            )
        for field in original["mechanics"]:
            node = {
                **original,
                "mechanics": {
                    k: v for k, v in original["mechanics"].items() if k != field
                },
            }
            n += reject(Slice({**g.nodes, subject: node}, g.edges, g.evidence))
    # A superficially valid alternative must not silently change who pays,
    # when a roll fires, or which portion takes half damage.
    original = g.nodes[owner]

    def replace(**fields):
        return Slice({**g.nodes, owner: {**original, **fields}}, g.edges, g.evidence)

    def terms(**fields):
        return replace(mechanics={**original["mechanics"], **fields})

    for boundary in ("end_caster_next_turn", "start_target_next_turn", "every_end"):
        n += reject((terms if hit else replace)(later_event=boundary))
    for bad in (True, 0, 3):
        n += reject(
            terms(miss_initial_divisor=bad) if hit else terms(success_divisor=bad)
        )
    n += reject(terms(type="unknown") if hit else replace(damage_type="unknown"))
    n += reject(terms(later_d4=-1) if hit else terms(delayed_dice=False))
    n += reject(
        Slice(
            g.nodes,
            [*g.edges, {"subject": owner, "predicate": "precedes", "object": owner}],
            g.evidence,
        )
    )
    n += reject(
        Slice(
            g.nodes,
            [*g.edges, {"subject": key, "predicate": "has_rule", "object": "turn"}],
            g.evidence,
        )
    )
    n += reject(
        Slice({k: v for k, v in g.nodes.items() if k != "turn"}, g.edges, g.evidence)
    )
    for policy in [
        "initiative_order",
        "damage_roll",
        "glossary_round_down" if hit else "save_damage_half",
    ]:
        n += reject(
            Slice(
                g.nodes,
                [
                    e
                    for e in g.edges
                    if e["subject"] != policy or e["predicate"] != "supported_by"
                ],
                g.evidence,
            )
        )
    for fields in [
        {"growth_scope": "initial_only" if hit else "both"},
        {"trigger": "failed_save" if hit else "hit"},
        {"fraction_scope": "both"},
        {"recurring": True},
    ]:
        n += reject(
            Slice({**g.nodes, owner: {**g.nodes[owner], **fields}}, g.edges, g.evidence)
        )
    for role, obj in [
        ("due_on", "round"),
        ("later_recipient", "wizard"),
        ("amount", "turn"),
    ]:
        n += reject(
            Slice(
                g.nodes,
                [
                    *g.edges,
                    {
                        "subject": owner,
                        "predicate": "uses_concept",
                        "role": role,
                        "object": obj,
                    },
                ],
                g.evidence,
            )
        )
    return n


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "bindings": om / "Docs/Plans/RulesGraph/srd-evidence-bindings.json",
        "protocol": om / "Research/preflight/srd-delayed-damage.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-delayed-damage.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    for k in (
        "line",
        "restore",
        "group",
        "cover",
        "wave",
        "fixed_area",
        "hit_duration",
        "save_condition",
        "condition_hit",
        "temporary",
        "secondary",
        "lethal",
        "cleanse",
        "prevention",
        "type_save",
        "mixed_save",
        "component_pools",
        "next_attack",
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-delayed-damage",
        DATA / "plan.json",
        paths["archive"],
        {"graph": "successor", "selection": "portfolio"},
        frozen,
        construct=lambda: paired(paths, state),
    ) as receipt:
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")
        print(
            receipt.stem,
            state["graph"],
            digest(canonical(state["routes"])),
            json.loads(receipt.read_bytes())["measurements"],
        )
        with Path(sys.argv[2]).open("xb") as out:
            out.write(canonical(state))


if __name__ == "__main__":
    main()
