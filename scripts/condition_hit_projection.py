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
from semantic_lifting.attacks import lower
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.srd_program import Review, Slice

DATA = portfolio.DATA.parent / "condition_hit"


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
    ):
        raw = portfolio.successor(raw, json.loads(paths[k].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    prior = extend(indexed(graph), portfolio.discover(graph, meta))
    prior = conditions(indexed(graph), prior)
    raw = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    found = portfolio.discover(graph, meta)
    opaque, omissions = controls(graph, meta, found)
    found = extend(indexed(graph), found)
    found = conditions(indexed(graph), found)
    prior_hashes = {
        k: digest(canonical(next(iter(routes.values())))) if routes else ""
        for k, (routes, _) in prior.items()
    }
    require(
        digest(canonical(prior_hashes))
        == "2681acace1818778f9840b9f8e6e1ce3a8bd1782c056ae94bc97c9f236283e0d",
        "revision 22 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_ray_of_sickness"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"attack"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 20, "lost prior")
    route = found[key][0]["attack"]
    (step,) = route["steps"]
    require(
        step["level"] == step["price"] == step["limit"] == step["count"] == 1
        and step["growth"] == {"basis": "slot", "base": 1, "increment": 1}
        and step["dice"] == 2
        and step["sides"] == 8
        and step["kind"] == "Poison"
        and step["scale"] == "dice"
        and step["on_hit"]["name"] == "Poisoned"
        and step["on_hit"]["until"] == "end_caster_next_turn",
        "reference",
    )
    aliases = {k: f"opaque-{i}" for i, k in enumerate(found)}
    other = renamed(graph, aliases)
    for alias in aliases.values():
        other.nodes[alias]["name"] = alias
    variants = conditions(indexed(other), {a: ({}, {}) for a in aliases.values()})
    require(
        {a for a, (ops, _) in variants.items() if ops} == {aliases["spell_color_spray"]}
        and variants[aliases["spell_color_spray"]][0]["condition"]["steps"]
        == found["spell_color_spray"][0]["condition"]["steps"],
        "opaque consequence",
    )
    negatives = exclusions(graph, key, route)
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


def exclusions(graph, key, route):
    def reject(g):
        try:
            lower(indexed(g), key)
        except Review:
            return 1
        raise AssertionError("incomplete condition route survived")

    patch = json.loads(
        (
            Path(os.environ["OM"]) / "Docs/Plans/RulesGraph/srd-condition-hit.json"
        ).read_bytes()
    )
    count = 0
    for edge in patch["edges"] + [
        {"subject": graph.concept(key, "attack_effect"), "role": "on_hit_condition"}
    ]:
        edges = [
            e for e in graph.edges if not all(e.get(k) == v for k, v in edge.items())
        ]
        require(len(edges) == len(graph.edges) - 1, "edge control")
        count += reject(Slice(graph.nodes, edges, graph.evidence))

    def edited(k, node):
        return Slice({**graph.nodes, k: node}, graph.edges, graph.evidence)

    for item in patch["nodes"]:
        k = item["id"]
        for field in item.keys() - {"id"}:
            node = dict(graph.nodes[k])
            del node[field]
            count += reject(edited(k, node))
    owner = graph.concept(key, "attack_effect")
    node = graph.nodes[owner]
    data = node["mechanics"]

    def changed(m):
        return edited(owner, dict(node, mechanics=m))

    for field in data:
        count += reject(changed({k: v for k, v in data.items() if k != field}))
    count += reject(changed(dict(data, other_rider=True)))
    step = route["steps"][0]
    for field, value, expected in [
        ("die_sides", 6, dict(step, sides=6)),
        (
            "extra_dice_per_slot",
            2,
            dict(step, growth=dict(step["growth"], increment=2)),
        ),
    ]:
        require(
            lower(indexed(changed({**data, field: value})), key)["steps"] == [expected],
            "transfer",
        )
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-condition-hit.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-condition-hit.json",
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
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-condition-hit",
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
