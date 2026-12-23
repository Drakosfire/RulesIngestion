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

DATA = portfolio.DATA.parent / "cover"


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
    for k in ("line", "restore", "group"):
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
        == "b4a57c9956710f2408ab31c2cc5d3c95d0d43e8d41c5bf55b355d3f342ebf07a",
        "revision 17 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_sacred_flame"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"damage"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 15, "lost prior")
    route = found[key][0]["damage"]
    (step,) = route["steps"]
    damage = step["damage"]
    require(
        step["level"] == step["price"] == 0
        and step["target"] == "single"
        and not step["concentration"]
        and graph.nodes[key]["range"] == "60 feet"
        and damage["damage_type"] == "Radiant"
        and damage["ability"] == "dexterity"
        and damage["base"] == 1
        and damage["sides"] == 8
        and damage["growth"]
        == {"basis": "character", "tiers": [(1, 1), (5, 2), (11, 3), (17, 4)]}
        and damage["success"] == {"kind": "none"}
        and damage["direct"]
        == {
            "visible": True,
            "blocked": ["total"],
            "save_bonus": {"none": 0, "half": 0, "three_quarters": 0},
        },
        "projection",
    )
    negatives = 0
    for edge in json.loads(paths["patch"].read_bytes())["edges"]:
        minus = Slice(
            graph.nodes, [e for e in graph.edges if e != edge], graph.evidence
        )
        require(not probe(indexed(minus), meta, key)[0], "survived " + str(edge))
        negatives += 1
    (owner,) = graph.links(key, "deals_damage")
    node = graph.nodes[owner]
    for field, value in [
        ("requires_visible_target", False),
        ("ignored_save_cover", ["Total Cover"]),
        ("ignored_save_cover", []),
    ]:
        updated = dict(node, mechanics={**node["mechanics"], field: value})
        altered = Slice({**graph.nodes, owner: updated}, graph.edges, graph.evidence)
        require(not probe(indexed(altered), meta, key)[0], "survived " + field)
        negatives += 1
    ordinary = Slice(
        {
            **graph.nodes,
            owner: dict(
                node, mechanics={**node["mechanics"], "ignored_save_cover": []}
            ),
        },
        [
            e
            for e in graph.edges
            if not (
                e["subject"] == owner
                and e["object"] in {"half_cover", "three_quarters_cover"}
            )
        ],
        graph.evidence,
    )
    reference = probe(indexed(ordinary), meta, key)[0]["damage"]["steps"][0]["damage"]
    require(
        reference
        == {
            **damage,
            "direct": {
                **damage["direct"],
                "save_bonus": {"none": 0, "half": 2, "three_quarters": 5},
            },
        },
        "ordinary bonus transfer",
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
        "cover_negatives": negatives,
    }


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-cover.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-cover.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    for k in ("line", "restore", "group"):
        paths[k] = paths["patch"].with_name(f"srd-{k}.json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-cover",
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
