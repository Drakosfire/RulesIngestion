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

DATA = portfolio.DATA.parent / "wave"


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
    for k in ("line", "restore", "group", "cover"):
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
        == "32c07b7241decb35e7a4a83d6b9adc30ed874abc68c772cebc1f38e1b2beae60",
        "revision 18 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_thunderwave"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"damage"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 16, "lost prior")
    route = found[key][0]["damage"]
    (step,) = route["steps"]
    damage = step["damage"]
    require(
        step["level"] == step["price"] == step["turn_limit"] == 1
        and step["target"] == "area_members"
        and step["shape"] == "cube"
        and step["extent"] == 15
        and damage["damage_type"] == "Thunder"
        and damage["ability"] == "constitution"
        and damage["base"] == 2
        and damage["sides"] == 8
        and damage["growth"] == {"basis": "slot", "base": 1, "increment": 1}
        and damage["success"] == {"kind": "floor", "divisor": 2}
        and damage["consequences"]
        == [
            {"when": "failure", "kind": "push_away", "feet": 10},
            {"when": "cast", "kind": "push_unsecured_inside_away", "feet": 10},
            {"when": "cast", "kind": "audible", "feet": 300},
        ],
        "projection",
    )
    require(
        "consequences"
        not in found["spell_lightning_bolt"][0]["damage"]["steps"][0]["damage"],
        "control",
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
    variant = altered(
        dict(
            node,
            push_on="success",
            audible_feet=90,
            mechanics={**node["mechanics"], "push_feet": 5},
        )
    )
    effects = variant["damage"]["steps"][0]["damage"]["consequences"]
    require(
        effects[0]["when"] == "success" and [e["feet"] for e in effects] == [5, 5, 90],
        "transfer",
    )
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
        "protocol": om / "Research/preflight/srd-wave.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-wave.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    for k in ("line", "restore", "group", "cover"):
        paths[k] = paths["patch"].with_name(f"srd-{k}.json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-wave",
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
