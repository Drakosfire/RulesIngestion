"""Recheck the frozen portfolio on both native graphs under the same compiler."""

import csv
import json
import os
import sys
from pathlib import Path

from mechanical_definitions.combat_export import GRAPH
from scripts import spell_projection as portfolio
from scripts.poison_projection import successor
from scripts.projection_probe import controls, indexed
from semantic_lifting.action_factory import lower
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.srd_program import Review, Slice
from semantic_lifting.temporary import extend as grants

DATA = portfolio.DATA.parent / "secondary"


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
        "temporary",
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
        == "73e9adfd78abca5ee962c3daa42113096142e9c7ef3c745dd9aa85f4c907c2ba",
        "revision 24 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_chain_lightning"
    require(
        changed == {key} and not prior[key][0] and set(found[key][0]) == {"damage"},
        "unexpected drift " + str(changed) + str(found[key][1]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 22, "lost prior")
    route = found[key][0]["damage"]
    (step,) = route["steps"]
    damage = step["damage"]
    selection = damage["selection"]
    require(
        step["target"] == "selected_recipients"
        and step["level"] == 6
        and step["price"] == step["turn_limit"] == 1
        and (damage["base"], damage["sides"], damage["damage_type"])
        == (10, 8, "Lightning")
        and damage["growth"] == {"basis": "fixed", "base": 6}
        and damage["success"] == {"kind": "floor", "divisor": 2}
        and damage["direct"]["save_bonus"]
        == {"none": 0, "half": 2, "three_quarters": 5}
        and selection["first_range_feet"] == 150
        and selection["secondary_from_first_feet"] == 30
        and [
            1
            + selection["base_secondary_count"]
            + (i - selection["base_slot"]) * selection["extra_secondary_per_slot"]
            for i in range(6, 10)
        ]
        == [4, 5, 6, 7],
        "reference",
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
        raise AssertionError("incomplete selection route survived")

    patch = json.loads(
        (
            Path(os.environ["OM"]) / "Docs/Plans/RulesGraph/srd-secondary.json"
        ).read_bytes()
    )
    count = 0
    owner = graph.concept(key, "target_selection")
    upgrade = graph.concept(owner, "additional_bolts_and_targets")
    damage = graph.concept(owner, "each_target_save_and_damage")
    for edge in patch["edges"] + [
        {"subject": owner, "role": "each_target_save_and_damage"},
        {"subject": owner, "role": "additional_bolts_and_targets"},
        *[
            {"subject": key, "predicate": "has_rule", "object": k}
            for k in (owner, upgrade, damage)
        ],
    ]:
        edges = [
            e for e in graph.edges if not all(e.get(k) == v for k, v in edge.items())
        ]
        require(len(edges) == len(graph.edges) - 1, "edge control")
        count += reject(Slice(graph.nodes, edges, graph.evidence))

    def edited(k, **fields):
        return Slice(
            {**graph.nodes, k: {**graph.nodes[k], **fields}},
            graph.edges,
            graph.evidence,
        )

    count += reject(edited(key, other_effect=True))
    for item in patch["nodes"]:
        k = item["id"]
        for field in item.keys() - {"id"}:
            incomplete = {a: b for a, b in graph.nodes[k].items() if a != field}
            count += reject(
                Slice({**graph.nodes, k: incomplete}, graph.edges, graph.evidence)
            )
    for k in (owner, upgrade, damage):
        data = graph.nodes[k]["mechanics"]
        count += reject(edited(k, other_effect=True))
        for field in data:
            count += reject(
                edited(k, mechanics={f: v for f, v in data.items() if f != field})
            )
    for k, field, value in [
        (owner, "first_visible_required", False),
        (owner, "unique_targets", False),
        (upgrade, "base_slot", 5),
        (upgrade, "extra_secondary_per_slot", 0),
    ]:
        count += reject(
            edited(k, mechanics={**graph.nodes[k]["mechanics"], field: value})
        )
    for k, field, value in [
        (owner, "first_range_feet", 90),
        (owner, "secondary_from_first_feet", 40),
        (owner, "base_secondary_count", 1),
        (upgrade, "extra_secondary_per_slot", 2),
        (damage, "dice_d8", 7),
    ]:
        g = edited(k, mechanics={**graph.nodes[k]["mechanics"], field: value})
        if field == "first_range_feet":
            count += reject(g)
            g.nodes[key] = dict(g.nodes[key], range=f"{value} feet")
        expected = json.loads(json.dumps(route["steps"]))
        d = expected[0]["damage"]
        if k == damage:
            d["base"] = value
        else:
            d["selection"][field] = value
        require(lower(indexed(g), key)["steps"] == expected, "independent " + field)
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-secondary.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-secondary.json",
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
        "temporary",
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-secondary",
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
