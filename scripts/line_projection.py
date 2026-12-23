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
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = portfolio.DATA.parent / "line"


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
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    prior = portfolio.discover(graph, meta)
    raw = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    found = portfolio.discover(graph, meta)
    opaque, omissions = controls(graph, meta, found)
    prior_hashes = {
        k: digest(canonical(next(iter(routes.values())))) if routes else ""
        for k, (routes, _) in prior.items()
    }
    require(
        digest(canonical(prior_hashes))
        == "935afb60bc516d03fc24cc38055401ad5da3fa61c5f7789d8bf9608935e9536d",
        "revision 14 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_lightning_bolt"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"damage"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 10, "lost prior")
    route = found[key][0]["damage"]
    (step,) = route["steps"]
    require(
        graph.nodes[key]["range"] == "Self"
        and step["level"] == 3
        and step["price"] == step["turn_limit"] == 1
        and not step["concentration"]
        and step["target"] == "area_members"
        and step["shape"] == "line"
        and step["extent"] == 100
        and step["width"] == 5
        and "radius" not in step
        and step["damage"]
        == {
            "op": "save_damage",
            "ability": "dexterity",
            "resolution": "saving_throw",
            "scope": "simultaneous",
            "damage_type": "Lightning",
            "base": 8,
            "sides": 6,
            "growth": {"basis": "slot", "base": 3, "increment": 1},
            "success": {"kind": "floor", "divisor": 2},
        },
        "wrong line",
    )
    (edge,) = [
        e
        for e in graph.edges
        if e["subject"] in route["proof"] and e.get("role") == "area_shape"
    ]
    owner = edge["subject"]
    minus = Slice(graph.nodes, [e for e in graph.edges if e != edge], graph.evidence)
    require(not probe(indexed(minus), meta, key)[0], "missing shape")
    negatives = 1
    for field, value in [
        ("line_length_feet", None),
        ("line_width_feet", None),
        ("line_length_feet", 0),
        ("line_width_feet", True),
        ("radius_feet", 5),
        ("cone_feet", 5),
    ]:
        node = graph.nodes[owner]
        data = dict(node["mechanics"])
        if value is None:
            del data[field]
        else:
            data[field] = value
        altered = Slice(
            {**graph.nodes, owner: {**node, "mechanics": data}},
            graph.edges,
            graph.evidence,
        )
        require(not probe(indexed(altered), meta, key)[0], "survived " + field)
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
        "shape_negatives": negatives,
    }


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-line.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-line.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-line",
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
