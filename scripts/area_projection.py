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

DATA = portfolio.DATA.parent / "ignition"


def paired(paths, output):
    raw = paths["archive"].read_bytes()
    root = paths["patch"].parent
    for name in portfolio.PATCHES:
        raw = portfolio.successor(
            raw, json.loads((root / f"srd-{name}.json").read_bytes())
        )
    raw = successor(raw, json.loads((root / "srd-poison-spray.json").read_bytes()))
    require(digest(raw) == GRAPH, "parent")
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    prior = portfolio.discover(graph, meta)
    raw = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    found = portfolio.discover(graph, meta)
    opaque, omissions = controls(graph, meta, found)
    expected = {
        row["spell"]: row["route_sha256"]
        for name in ["prior", "delta"]
        for row in csv.DictReader(paths[name].read_text().splitlines())
    }
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339
        and inventory == prior.keys() == found.keys() == expected.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    checks = {
        "spell_burning_hands": (1, 3, "cone", 15),
        "spell_fireball": (3, 8, "sphere", 20),
    }
    require(changed == checks.keys(), "drift " + str(changed))
    retained = negatives = 0
    for key, (routes, _) in prior.items():
        require(
            (digest(canonical(next(iter(routes.values())))) if routes else "")
            == expected[key],
            "prior proof " + key,
        )
        retained += bool(routes)
    for key, (level, count, shape, size) in checks.items():
        require(not prior[key][0] and set(found[key][0]) == {"damage"}, "gain")
        route = found[key][0]["damage"]
        (step,) = route["steps"]
        require(
            step["level"] == level
            and step["price"] == step["turn_limit"] == 1
            and not step["concentration"]
            and step["target"] == "area_members"
            and step["shape"] == shape
            and step["extent"] == size
            and step["damage"]
            == {
                "op": "save_damage",
                "ability": "dexterity",
                "resolution": "saving_throw",
                "scope": "simultaneous",
                "damage_type": "Fire",
                "base": count,
                "sides": 6,
                "growth": {"basis": "slot", "base": level, "increment": 1},
                "success": {"kind": "floor", "divisor": 2},
                "area_effect": {
                    "condition": "burning",
                    "requires": ["flammable"],
                    "exclude": ["worn", "carried"],
                },
            },
            "wrong projection",
        )
        for role in (
            "area_consequence",
            "object_condition",
            "area_shape" if shape == "cone" else "sphere",
        ):
            edges = [
                e
                for e in graph.edges
                if e["subject"] in route["proof"]
                and (
                    e.get("role") == role
                    or (role == "sphere" and e["object"] == "sphere")
                )
            ]
            require(len(edges) == 1, "edge coverage " + role)
            minus = Slice(
                graph.nodes, [e for e in graph.edges if e not in edges], graph.evidence
            )
            require(not probe(indexed(minus), meta, key)[0], "survived " + role)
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
        "rider_negatives": negatives,
    }


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-ignition.md",
        "patch": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-ignition",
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
