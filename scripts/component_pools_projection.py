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

DATA = portfolio.DATA.parent / "component_pools"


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
        "secondary",
        "lethal",
        "cleanse",
        "prevention",
        "type_save",
        "mixed_save",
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
        == "ceaad78ea8a69c8d2137e22ae38a5a737065f4311892f3ed81f5aee201fa1d53",
        "revision 30 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    key = "spell_ice_storm"
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 32 and changed == {key}, "portfolio drift " + str(changed))
    require(lower(indexed(graph), key) == found[key][0]["damage"], "damage route")
    (step,) = found[key][0]["damage"]["steps"]
    term = step["damage"]
    require(
        step["level"] == 4
        and step["radius"] == 20
        and step["ability"] == "dexterity"
        and step["price"] == step["turn_limit"] == 1
        and term["mixed"]["height"] == 40
        and term["pools"]
        == [
            {"type": "Bludgeoning", "base": 2, "sides": 10, "increment": 1},
            {"type": "Cold", "base": 4, "sides": 6, "increment": 0},
        ]
        and term["terrain"]
        == {
            "terrain": "Difficult Terrain",
            "ends": "end_of_casters_next_turn",
            "substrate": "ground_in_cylinder",
            "extra_foot_per_foot": 1,
        },
        "components",
    )
    negatives = exclusions(graph, key, step)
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


def exclusions(g, key, step):
    (owner,) = g.links(key, "deals_damage")

    def changed(k, **kw):
        return Slice({**g.nodes, k: {**g.nodes[k], **kw}}, g.edges, g.evidence)

    def reject(v):
        try:
            lower(indexed(v), key)
        except Review:
            return 1
        raise AssertionError("incomplete mixed rule survived")

    ground = g.concept(owner, "ground_effect")
    (scale,) = g.links(key, "scales_damage_by")
    count = 0
    for edge in g.edges:
        if edge["subject"] in {owner, scale, ground} and edge.get("role"):
            count += reject(
                Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
            )
    for k in [owner, scale, ground]:
        terms = g.nodes[k]["mechanics"]
        for field in terms:
            count += reject(
                changed(k, mechanics={n: v for n, v in terms.items() if n != field})
            )
    increments = g.nodes[scale]["mechanics"]
    for value in [-1, False, 1]:
        count += reject(
            changed(scale, mechanics={**increments, "extra_cold_d6_per_slot": value})
        )
    count += reject(
        changed(
            ground, mechanics={**g.nodes[ground]["mechanics"], "ends": "end_of_turn"}
        )
    )
    count += reject(changed(key, range="Self"))
    terms = g.nodes[owner]["mechanics"]
    count += reject(changed(owner, mechanics={**terms, "base_fire_d8": 1}))
    v = changed(owner, mechanics={**terms, "base_cold_d6": 5})
    t = step["damage"]
    expected = {**t, "pools": [t["pools"][0], {**t["pools"][1], "base": 5}]}
    require(
        lower(indexed(v), key)["steps"] == [{**step, "damage": expected}],
        "independent pool",
    )
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-component-pools.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-component-pools.json",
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
        "secondary",
        "lethal",
        "cleanse",
        "prevention",
        "type_save",
        "mixed_save",
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-component-pools",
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
