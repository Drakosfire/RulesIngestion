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
from semantic_lifting.srd_program import Review, Slice
from semantic_lifting.temporary import GRANT, REPLACE, lower
from semantic_lifting.temporary import extend as grants

DATA = portfolio.DATA.parent / "temporary"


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
        == "2ad2ec0466e1a577cd75de2b614e884eb3936fe599630adf732d90d0ab930cb9",
        "revision 23 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_false_life"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"temporary"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 21, "lost prior")
    route = found[key][0]["temporary"]
    (step,) = route["steps"]
    require(
        step["level"] == step["turn_limit"] == step["price"] == 1
        and step["target"] == "caster"
        and (step["base"], step["sides"], step["flat"], step["extra_per_slot"])
        == (2, 4, 4, 5)
        and step["policy"]["choices"] == ["keep_old", "take_new"],
        "reference",
    )
    require(
        all(not found[k][0] for k in ("spell_aid", "spell_heroism")), "negative roots"
    )
    aliases = {k: f"opaque-{i}" for i, k in enumerate(found)}
    other = renamed(graph, aliases)
    for alias in aliases.values():
        other.nodes[alias]["name"] = alias
    variants = grants(indexed(other), {a: ({}, {}) for a in aliases.values()})
    require(
        {a for a, (ops, _) in variants.items() if ops} == {aliases[key]}
        and variants[aliases[key]][0]["temporary"]["steps"]
        == found[key][0]["temporary"]["steps"],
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
        raise AssertionError("incomplete grant route survived")

    patch = json.loads(
        (
            Path(os.environ["OM"]) / "Docs/Plans/RulesGraph/srd-temporary.json"
        ).read_bytes()
    )
    count = 0
    owner = next(iter(graph.links(key, "has_rule")))
    resource = graph.concept(owner, GRANT)
    absorb = graph.concept(resource, "absorption")
    replacement = graph.concept(owner, REPLACE)
    for edge in patch["edges"] + [
        {"subject": owner, "role": GRANT},
        {"subject": owner, "role": REPLACE},
        {"subject": absorb, "role": "expiration"},
        {"subject": key, "predicate": "has_rule"},
    ]:
        edges = [
            e for e in graph.edges if not all(e.get(k) == v for k, v in edge.items())
        ]
        require(len(edges) == len(graph.edges) - 1, "edge control")
        count += reject(Slice(graph.nodes, edges, graph.evidence))

    def edited(k, node):
        return Slice({**graph.nodes, k: node}, graph.edges, graph.evidence)

    for key_with_terms in (key, owner):
        count += reject(
            edited(
                key_with_terms,
                dict(graph.nodes[key_with_terms], additional_consequence=True),
            )
        )
    for item in patch["nodes"]:
        k = item["id"]
        for field in item.keys() - {"id"}:
            node = dict(graph.nodes[k])
            del node[field]
            count += reject(edited(k, node))
    for k, field, value in [
        (owner, "recipients", "chosen"),
        (key, "range", "Touch"),
        (key, "duration", "1 minute"),
        (
            absorb,
            "mechanics",
            {"damage_order": ["actual_hit_points", "temporary_hit_points"]},
        ),
        (replacement, "mechanics", {"choices": ["add"]}),
    ]:
        count += reject(edited(k, {**graph.nodes[k], field: value}))
    node = graph.nodes[owner]
    data = node["mechanics"]

    def changed(m):
        return edited(owner, dict(node, mechanics=m))

    for field in data:
        count += reject(changed({k: v for k, v in data.items() if k != field}))
    count += reject(changed(dict(data, other_rider=True)))
    step = route["steps"][0]
    for field, value, expected in [
        ("base_d4", 3, dict(step, base=3)),
        ("flat_base", 2, dict(step, flat=2)),
        ("extra_temporary_hp_per_slot", 7, dict(step, extra_per_slot=7)),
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
        "protocol": om / "Research/preflight/srd-temporary.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-temporary.json",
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
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-temporary",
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
