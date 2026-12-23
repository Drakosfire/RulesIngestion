"""Recheck the frozen portfolio on both native graphs under the same compiler."""

import csv
import json
import os
import sys
from pathlib import Path

from mechanical_definitions.combat_export import GRAPH
from scripts import spell_projection as portfolio
from scripts.lifecycle_build import renamed
from scripts.poison_projection import successor
from scripts.projection_probe import controls, indexed
from semantic_lifting.restoration import extend, lower
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Review, Slice

DATA = portfolio.DATA.parent / "restore"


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
    raw = portfolio.successor(raw, json.loads(paths["line"].read_bytes()))
    require(
        digest(raw)
        == "9d277f001fe5998e1805ecad2fb7c807ee0d1cd3dc8e371759bd01b508d0ab7d",
        "revision 15",
    )
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    prior = extend(indexed(graph), portfolio.discover(graph, meta))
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
        == "ed5b9273541c852560aa2dbad5b11c0fa9a33baac5f740613970cbc81f3438e8",
        "revision 15 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    require(prior == found, "frozen probe drift")
    found = extend(indexed(graph), found)
    changed = {key for key in found if found[key] != prior[key]}
    checks = {
        "spell_cure_wounds": (8, "Touch", "Action", False),
        "spell_healing_word": (4, "60 feet", "Bonus Action", True),
    }
    require(changed == checks.keys(), "inventory drift " + str(changed))
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 11, "prior controls")
    names = {k: f"opaque-{i}" for i, k in enumerate(found)}
    other = renamed(graph, names)
    for alias in names.values():
        other.nodes[alias]["name"] = alias
    alt = extend(indexed(other), {v: ({}, {}) for v in names.values()})
    require(
        {k for k, (routes, _) in alt.items() if routes} == {names[k] for k in checks},
        "alias inventory",
    )
    negatives = 0
    for key, (sides, distance, casting, visible) in checks.items():
        routes, errors = found[key]
        require(set(routes) == {"recovery"}, str(errors))
        (step,) = routes["recovery"]["steps"]
        require(
            alt[names[key]][0]["recovery"]["steps"] == [step], "identity dependence"
        )
        require(
            step["op"] == "restore_hp"
            and step["level"] == step["price"] == step["turn_limit"] == 1
            and step["sides"] == sides
            and step["base"] == 2
            and step["growth"] == {"basis": "slot", "base": 1, "increment": 2}
            and step["range"] == distance
            and step["visible"] is visible
            and step["casting_time"] == casting
            and step["modifiers"][17] == 4
            and step["target"] == "single"
            and not step["restore_temporary"]
            and step["policy"] == {"cap": "maximum_hp", "excess": "lost"},
            "recovery drift",
        )
        (owner,) = graph.links(key, "restores_hit_points")
        for edge in graph.edges:
            if not (
                (
                    edge["subject"] == key
                    and edge["predicate"] in {"has_rule", "restores_hit_points"}
                )
                or (
                    edge["subject"] == owner
                    and edge.get("role")
                    in {
                        "modifier",
                        "recovery",
                        "temporary",
                        "ability_policy",
                        "scale_basis",
                        "recipient",
                    }
                )
            ):
                continue
            minus = Slice(
                graph.nodes, [e for e in graph.edges if e != edge], graph.evidence
            )
            try:
                lower(indexed(minus), key)
            except Review:
                negatives += 1
            else:
                require(False, "survived missing role")
        minus = Slice(
            graph.nodes,
            [
                e
                for e in graph.edges
                if not (e["subject"] == owner and e["predicate"] == "supported_by")
            ],
            graph.evidence,
        )
        try:
            lower(indexed(minus), key)
        except Review:
            negatives += 1
        else:
            require(False, "survived missing evidence")
    require(negatives == 18, "negative inventory")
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
        "recovery_negatives": negatives,
    }


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-restore.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "line": om / "Docs/Plans/RulesGraph/srd-line.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-restore.json",
        "archive": Path(sys.argv[1]),
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-restore",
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
