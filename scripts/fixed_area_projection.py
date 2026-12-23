"""Recheck the frozen portfolio on both native graphs under the same compiler."""

import csv
import json
import os
import sys
from pathlib import Path

from mechanical_definitions.combat_export import GRAPH
from scripts import spell_projection as portfolio
from scripts.poison_projection import successor
from scripts.projection_probe import controls, indexed, probe
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = portfolio.DATA.parent / "fixed_area"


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
    for k in ("line", "restore", "group", "cover", "wave"):
        raw = portfolio.successor(raw, json.loads(paths[k].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    prior = extend(indexed(graph), portfolio.discover(graph, meta))
    raw = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    found = portfolio.discover(graph, meta)
    opaque, omissions = controls(graph, meta, found)
    found = extend(indexed(graph), found)
    prior_hashes = {
        k: digest(canonical(next(iter(routes.values())))) if routes else ""
        for k, (routes, _) in prior.items()
    }
    require(
        digest(canonical(prior_hashes))
        == "5dc1b7bb7b675a6d81e4d9e7de8a441ef2194192a3cd8f7aa3e85af5a934921e",
        "revision 19 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_fire_storm"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"damage"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 17, "lost prior")
    route = found[key][0]["damage"]
    (step,) = route["steps"]
    damage = step["damage"]
    require(
        step["level"] == 7
        and step["price"] == step["turn_limit"] == 1
        and step["target"] == "area_members"
        and step["shape"] == "adjacent_cubes"
        and step["extent"] == step["maximum_cubes"] == 10
        and step["range_feet"] == 150
        and damage["damage_type"] == "Fire"
        and damage["ability"] == "dexterity"
        and damage["base"] == 7
        and damage["sides"] == 10
        and damage["growth"] == {"basis": "fixed", "base": 7}
        and damage["success"] == {"kind": "floor", "divisor": 2}
        and damage["area_effect"]
        == {
            "condition": "burning",
            "requires": ["flammable"],
            "exclude": ["worn", "carried"],
        },
        "projection",
    )
    control = found["spell_fireball"][0]["damage"]["steps"][0]["damage"]
    require(
        control["growth"]["basis"] == "slot"
        and control["area_effect"] == damage["area_effect"],
        "ignition transfer",
    )
    negatives = 0
    patch = json.loads(paths["patch"].read_bytes())
    for edge in patch["edges"]:
        minus = Slice(
            graph.nodes, [e for e in graph.edges if e != edge], graph.evidence
        )
        require(not probe(indexed(minus), meta, key)[0], "survived " + str(edge))
        negatives += 1
    (owner,) = graph.links(key, "deals_damage")
    node = graph.nodes[owner]

    def altered(updated):
        variant = Slice({**graph.nodes, owner: updated}, graph.edges, graph.evidence)
        return probe(indexed(variant), meta, key)[0]

    for field in patch["nodes"][0]:
        if field != "id":
            require(
                not altered({k: v for k, v in node.items() if k != field}),
                "survived " + field,
            )
            negatives += 1
    require(
        not altered(dict(node, mechanics={**node["mechanics"], "radius_feet": 10})),
        "contradictory area",
    )
    negatives += 1
    for mutation in (
        {"extra_d10_per_slot": 1},
        {"requires_adjacent_cube_for_each": False},
        {"maximum_cubes": 1},
        {"range_feet": 120},
        {"dice": True},
    ):
        require(
            not altered(dict(node, mechanics={**node["mechanics"], **mutation})),
            "invalid area",
        )
        negatives += 1
    variant = altered(
        dict(node, mechanics={**node["mechanics"], "maximum_cubes": 4, "dice": 3})
    )
    result = variant["damage"]["steps"][0]
    require(result["maximum_cubes"] == 4 and result["damage"]["base"] == 3, "transfer")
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


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-fixed-area.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-fixed-area.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    for k in ("line", "restore", "group", "cover", "wave"):
        paths[k] = paths["patch"].with_name(f"srd-{k}.json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-fixed-area",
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
