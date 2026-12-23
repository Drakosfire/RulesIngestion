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
from semantic_lifting.action_factory import lower
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.srd_program import Review, Slice
from semantic_lifting.temporary import extend as grants

DATA = portfolio.DATA.parent / "mixed_save"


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
    ):
        raw = portfolio.successor(raw, json.loads(paths[k].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    prior = extend(indexed(graph), portfolio.discover(graph, meta))
    prior = grants(indexed(graph), conditions(indexed(graph), prior))
    raw = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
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
        == "be9183528b30af0d470028c1189ddf06fd61d71d4f773135489d21311faca835",
        "revision 29 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    expected = {
        "spell_flame_strike": (5, 5, ["Fire", "Radiant"]),
        "spell_meteor_swarm": (9, 20, ["Bludgeoning", "Fire"]),
    }
    require(
        changed == expected.keys(), str(changed) + str([found[k][1] for k in expected])
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 30, "prior routes")
    negatives = 0
    for key, (level, dice, kinds) in expected.items():
        require(set(found[key][0]) == {"damage"}, "damage only")
        (step,) = found[key][0]["damage"]["steps"]
        t = step["damage"]
        require(
            step["level"] == level
            and step["ability"] == "dexterity"
            and step["price"] == step["turn_limit"] == 1
            and t["base"] == dice
            and t["sides"] == 6
            and t["mixed"]["types"] == kinds
            and t["success"] == {"kind": "floor", "divisor": 2},
            "typed dice",
        )
        if level == 5:
            require(
                t["growth"] == {"basis": "slot", "base": 5, "increment": 1}
                and step["radius"] == 10
                and t["mixed"]["height"] == 40,
                "cylinder",
            )
        else:
            require(
                t["growth"] == {"basis": "fixed", "base": 9}
                and step["radius"] == 40
                and t["mixed"]["points"] == 4
                and t["object_damage"]["ignite"] == "flammable",
                "union",
            )
        negatives += exclusions(graph, key, step)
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


def exclusions(g, key, step):
    (owner,) = g.links(key, "deals_damage")

    def changed(k, **kw):
        return Slice({**g.nodes, k: {**g.nodes[k], **kw}}, g.edges, g.evidence)

    def reject(v):
        try:
            lower(indexed(v), key)
        except Review:
            return 1
        raise AssertionError("incomplete mixed rule survived")

    count = reject(changed(key, extra_rider=True))
    count += reject(
        Slice(
            g.nodes,
            [
                *g.edges,
                {
                    "subject": owner,
                    "predicate": "uses_concept",
                    "role": "undead_saving_throw",
                    "object": "disadvantage",
                },
            ],
            g.evidence,
        )
    )
    for edge in g.edges:
        if edge["subject"] in {key, owner} and edge.get("role") in {
            "component_type",
            "component_domain",
            "resolution",
            "recipient_kind",
            "distribution",
            "scale_basis",
            "save_ability",
            "amount",
            "success_policy",
            "area_shape",
            "each_impact_area",
            "object_damage",
        }:
            count += reject(
                Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
            )
    for field in (
        "fraction_scope",
        "allocation_scope",
        "successful_save",
        "recipients",
    ):
        count += reject(changed(owner, **{field: "invalid"}))
    terms = g.nodes[owner]["mechanics"]
    for k in terms:
        count += reject(
            changed(owner, mechanics={n: v for n, v in terms.items() if n != k})
        )
    if "failure_damage" in terms:
        count += reject(changed(owner, mechanics={**terms, "maximum_applications": 2}))
        count += reject(
            changed(
                owner,
                mechanics={**terms, "failure_damage": {"Fire": "20d6", "Cold": "19d6"}},
            )
        )
        obj = g.concept(owner, "object_damage")
        count += reject(
            changed(
                obj,
                mechanics={
                    **g.nodes[obj]["mechanics"],
                    "flammable_object_burns": False,
                },
            )
        )
        sub = {"failure_damage": {"Bludgeoning": "20d6", "Cold": "20d6"}}
        kinds = ["Bludgeoning", "Cold"]
    else:
        count += reject(
            changed(owner, mechanics={**terms, "damage_types": ["Fire", "Fire"]})
        )
        count += reject(
            changed(owner, mechanics={**terms, "damage_types": ["Fire", "Unknown"]})
        )
        kinds = ["Cold", "Radiant"]
        sub = {"damage_types": kinds}
    v = changed(owner, mechanics={**terms, **sub})
    damage = step["damage"]
    expected = {
        **damage,
        "damage_type": " + ".join(kinds),
        "mixed": {**damage["mixed"], "types": kinds},
    }
    require(
        lower(indexed(v), key)["steps"] == [{**step, "damage": expected}],
        "typed substitution",
    )
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-mixed-save.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-mixed-save.json",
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
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-mixed-save",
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
