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
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.save_condition import lower
from semantic_lifting.srd_program import Review, Slice

DATA = portfolio.DATA.parent / "save_condition"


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
        == "e521b916457160f80379a2b038ffc9c6102be8ea13ee82c971560daba5009616",
        "revision 21 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_color_spray"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"condition"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 19, "lost prior")
    route = found[key][0]["condition"]
    (step,) = route["steps"]
    require(
        step["level"] == step["price"] == step["turn_limit"] == 1
        and step["ability"] == "Constitution"
        and step["cone_feet"] == 15
        and step["on_failure"]["name"] == "Blinded"
        and step["on_failure"]["until"] == "end_caster_next_turn",
        "reference",
    )
    aliases = {k: f"opaque-{i}" for i, k in enumerate(found)}
    other = renamed(graph, aliases)
    for alias in aliases.values():
        other.nodes[alias]["name"] = alias
    variants = conditions(indexed(other), {a: ({}, {}) for a in aliases.values()})
    require(
        {a for a, (ops, _) in variants.items() if ops} == {aliases[key]}
        and variants[aliases[key]][0]["condition"]["steps"] == route["steps"],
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

    count = 0
    for subject, predicate, obj, role in route["edges"]:
        if (
            not role
            and predicate != "has_rule"
            and obj not in ("advantage", "disadvantage", "creature")
        ):
            continue
        edges = [
            e
            for e in graph.edges
            if (e["subject"], e["predicate"], e["object"], e.get("role", ""))
            != (subject, predicate, obj, role)
        ]
        count += reject(Slice(graph.nodes, edges, graph.evidence))
    owner = next(iter(graph.links(key, "has_rule")))
    rule = graph.concept(
        graph.concept(owner, "failed_save_condition"), "condition_definition"
    )
    for k, fields in [
        (owner, ("recipients", "successful_save", "slot_effect_policy")),
        (rule, ("automatic_failure", "cannot_see", "mechanics")),
    ]:
        for field in fields:
            node = {a: b for a, b in graph.nodes[k].items() if a != field}
            count += reject(
                Slice({**graph.nodes, k: node}, graph.edges, graph.evidence)
            )
    for k in (key, owner, rule):
        count += reject(
            Slice(
                {**graph.nodes, k: dict(graph.nodes[k], other_consequence=True)},
                graph.edges,
                graph.evidence,
            )
        )
    data = graph.nodes[owner]["mechanics"]

    def changed(m):
        return Slice(
            {**graph.nodes, owner: dict(graph.nodes[owner], mechanics=m)},
            graph.edges,
            graph.evidence,
        )

    for field in data:
        count += reject(changed({a: b for a, b in data.items() if a != field}))
    for field, value in [
        ("save", "Luck"),
        ("cone_feet", True),
        ("until", "round_end"),
        ("failed_condition", "Other"),
        ("damage", 1),
    ]:
        count += reject(changed({**data, field: value}))
    for field, value, result in [
        ("cone_feet", 30, "cone_feet"),
        ("save", "Wisdom", "ability"),
    ]:
        alt = lower(indexed(changed({**data, field: value})), key)
        require(alt["steps"][0] == {**route["steps"][0], result: value}, "transfer")
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-save-condition.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-save-condition.json",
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
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-save-condition",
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
