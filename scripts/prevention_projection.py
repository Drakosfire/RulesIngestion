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
from semantic_lifting.attacks import lower
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.srd_program import Review, Slice
from semantic_lifting.temporary import extend as grants

DATA = portfolio.DATA.parent / "prevention"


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
        == "4679971d5b2b415e9080966a10c14faad0dcdaf5f8ab1f0ae9c17ab67709e082",
        "revision 27 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    expected = {
        "spell_chill_touch": ("Necrotic", 10, "regain_hp", "source_next_end"),
        "spell_shocking_grasp": (
            "Lightning",
            8,
            "opportunity_attack",
            "target_next_start",
        ),
    }
    require(
        changed == expected.keys(), str(changed) + str([found[k][1] for k in expected])
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 26, "lost prior")
    negatives = 0
    for k, (kind, sides, op, bound) in expected.items():
        require(set(found[k][0]) == {"attack"}, "multiple routes")
        (step,) = found[k][0]["attack"]["steps"]
        require(
            step["delivery"] == "melee"
            and step["price"] == step["level"] == 0
            and step["dice"] == step["count"] == 1
            and step["kind"] == kind
            and step["sides"] == sides
            and step["scale"] == "dice"
            and step["growth"]
            == {"basis": "character", "tiers": [(1, 1), (5, 2), (11, 3), (17, 4)]}
            and step["on_hit"]
            == {"kind": "prevent", "operation": op, "expires": bound},
            "reference",
        )
        negatives += exclusions(graph, k, step)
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
    owner = g.concept(key, "attack_effect")
    rule = g.concept(owner, "hit_temporarily_prevents")

    def changed(k, **kw):
        return Slice({**g.nodes, k: {**g.nodes[k], **kw}}, g.edges, g.evidence)

    def reject(v):
        try:
            lower(indexed(v), key)
        except Review:
            return 1
        raise AssertionError("incomplete prohibition survived")

    count = 0
    for edge in g.edges:
        if edge["subject"] == owner and edge.get("role") in {
            "melee_spell_attack",
            "hit_temporarily_prevents",
            "expires_by_turn",
            "hit_recipient",
            "character_level_scaling",
            "cantrip_level_scaling",
        }:
            count += reject(
                Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
            )
    for subject in (rule, owner):
        count += reject(
            Slice(
                g.nodes,
                [
                    e
                    for e in g.edges
                    if not (
                        e["subject"] == subject and e["predicate"] == "supported_by"
                    )
                ],
                g.evidence,
            )
        )
    count += reject(changed(key, range="60 feet"))
    count += reject(changed(rule, operation="reaction"))
    count += reject(changed(owner, attack_count=2))
    terms = g.nodes[owner]["mechanics"]
    for field in terms:
        count += reject(
            changed(owner, mechanics={k: v for k, v in terms.items() if k != field})
        )
    count += reject(changed(owner, mechanics={**terms, "extra_rider": True}))
    if "dice_by_level" in g.nodes[owner]:
        v = changed(owner, die_sides=12)
        count += reject(changed(owner, dice_by_level={"1": 1, "5": 2}))
    else:
        v = changed(
            owner,
            die_sides=12,
            mechanics={
                **{k: v for k, v in terms.items() if k != "base_d10"},
                "base_d12": 1,
            },
        )
        count += reject(changed(owner, die_sides=12))
    require(
        lower(indexed(v), key)["steps"] == [{**step, "sides": 12}], "quantity transfer"
    )
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-prevention.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-prevention.json",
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
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-prevention",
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
