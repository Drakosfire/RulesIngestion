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

DATA = portfolio.DATA.parent / "hit_duration"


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
    for k in ("line", "restore", "group", "cover", "wave", "fixed_area"):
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
        == "6eb0d10f8ea82246c592e41bdc01ace9710c3b3bdd884470f8c6a0286ed572d6",
        "revision 20 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_ray_of_frost"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"attack"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 18, "lost prior")
    route = found[key][0]["attack"]
    (step,) = route["steps"]
    require(
        step["level"] == step["price"] == 0
        and step["count"] == step["dice"] == 1
        and step["kind"] == "Cold"
        and step["sides"] == 8
        and step["growth"]
        == {"basis": "character", "tiers": [(1, 1), (5, 2), (11, 3), (17, 4)]}
        and step["on_hit"]
        == {
            "kind": "reduce_speed",
            "feet": 10,
            "include_special": True,
            "expires": "source_next_start",
        },
        "timed attack",
    )
    require(
        "on_hit" not in found["spell_poison_spray"][0]["attack"]["steps"][0], "control"
    )
    negatives = 0
    patch = json.loads(paths["patch"].read_bytes())
    for edge in patch["edges"]:
        minus = Slice(
            graph.nodes, [e for e in graph.edges if e != edge], graph.evidence
        )
        require(not probe(indexed(minus), meta, key)[0], "survived " + str(edge))
        negatives += 1
    (owner,) = graph.links(key, "uses_concept", "attack_effect")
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
    for mutation in (
        {"speed_reduction_feet": True},
        {"ends": "round_end"},
        {"attack_count": 3},
        {"dice_by_level": {}},
    ):
        require(
            not altered(dict(node, mechanics={**node["mechanics"], **mutation})),
            "invalid modifier",
        )
        negatives += 1
    for role in ("temporary_speed_reduction", "temporary_speed_change_context"):
        minus = Slice(
            graph.nodes,
            [
                e
                for e in graph.edges
                if not (e["subject"] == owner and e.get("role") == role)
            ],
            graph.evidence,
        )
        require(not probe(indexed(minus), meta, key)[0], "missing speed rule")
        negatives += 1
    variant = altered(
        dict(node, mechanics={**node["mechanics"], "speed_reduction_feet": 15})
    )
    require(variant["attack"]["steps"][0]["on_hit"]["feet"] == 15, "transfer")
    for field in node["mechanics"]:
        reduced = {k: v for k, v in node["mechanics"].items() if k != field}
        require(not altered(dict(node, mechanics=reduced)), "omitted " + field)
        negatives += 1
    require(not altered(dict(node, speed_trigger="damage")), "wrong trigger")
    negatives += 1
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
        "protocol": om / "Research/preflight/srd-hit-duration.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-hit-duration.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    for k in ("line", "restore", "group", "cover", "wave", "fixed_area"):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-hit-duration",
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
