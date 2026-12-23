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

DATA = portfolio.DATA.parent / "type_save"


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
        == "64856b89bd5f3e5df6ffd13a92223a75b6b9f2290e3266fe7e5c69ae1d2326c6",
        "revision 28 proof drift",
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
        "spell_shatter": ("Construct", "disadvantage", 2, 3, "Thunder"),
        "spell_blight": ("Plant", "fail", 4, 8, "Necrotic"),
    }
    require(
        changed == expected.keys(), str(changed) + str([found[k][1] for k in expected])
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 28, "lost prior")
    negatives = 0
    for k, (tag, op, level, dice, kind) in expected.items():
        require(set(found[k][0]) == {"damage"}, "multiple routes")
        (step,) = found[k][0]["damage"]["steps"]
        term = step["damage"]
        require(
            step["level"] == level
            and step["turn_limit"] == step["price"] == 1
            and step["ability"] == "constitution"
            and not step["concentration"]
            and term["type_save"] == {"type": tag, "op": op}
            and term["base"] == dice
            and term["sides"] == 8
            and term["damage_type"] == kind
            and term["success"] == {"kind": "floor", "divisor": 2}
            and term["growth"] == {"basis": "slot", "base": level, "increment": 1},
            "reference",
        )
        if k == "spell_shatter":
            require(
                step["target"] == "area_members"
                and step["radius"] == 10
                and term["object_damage"]
                == {
                    "requires": ["nonmagical"],
                    "amount": "shared_roll",
                    "exclude": ["worn", "carried"],
                },
                "sphere",
            )
        else:
            require(
                step["target"] == "single"
                and term["visible"]
                and term["alternative"]
                == {
                    "requires_nonmagical_noncreature_plant": True,
                    "effect": "withers_and_dies",
                    "save": False,
                },
                "plant",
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
    (owner,) = g.links(key, "deals_damage")
    domain = g.concept(owner, "save_type_domain")

    def changed(k, **kw):
        return Slice({**g.nodes, k: {**g.nodes[k], **kw}}, g.edges, g.evidence)

    def reject(v):
        try:
            lower(indexed(v), key)
        except Review:
            return 1
        raise AssertionError("incomplete type rule survived")

    count = reject(changed(key, extra_rider=True))
    count += reject(
        Slice(
            g.nodes,
            [
                *g.edges,
                {
                    "subject": owner,
                    "predicate": "uses_concept",
                    "role": "undead_saving_throw",
                    "object": "disadvantage",
                },
            ],
            g.evidence,
        )
    )
    for edge in g.edges:
        if edge["subject"] in {owner, key} and edge.get("role") in {
            "save_type_domain",
            "recipient_kind",
            "alternative_target",
            "alternative_noncreature_plant_target",
            "construct_saving_throw",
            "object_damage_amount",
            "spell_area_shape",
            "success_policy",
            "amount",
        }:
            count += reject(
                Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
            )
    count += reject(
        Slice(
            g.nodes,
            [
                e
                for e in g.edges
                if not (e["subject"] == domain and e["predicate"] == "supported_by")
            ],
            g.evidence,
        )
    )
    count += reject(changed(domain, values=["Humanoid"]))
    terms = g.nodes[owner]["mechanics"]
    for field in terms:
        count += reject(
            changed(owner, mechanics={k: v for k, v in terms.items() if k != field})
        )
    count += reject(changed(owner, mechanics={**terms, "extra_rider": True}))
    if "automatic_failure_type" in terms:
        count += reject(
            changed(owner, mechanics={**terms, "automatic_failure_type": "Shrub"})
        )
        count += reject(changed(owner, mechanics={**terms, "visible_required": False}))
        alt = g.concept(key, "alternative_target")
        count += reject(
            changed(alt, mechanics={**g.nodes[alt]["mechanics"], "save": True})
        )
        v = changed(owner, mechanics={**terms, "automatic_failure_type": "Fey"})
    else:
        count += reject(changed(owner, radius_feet=0))
        count += reject(changed(owner, object_damage={"amount": "half"}))
        count += reject(
            changed(owner, mechanics={**terms, "disadvantaged_creature_types": ["Fey"]})
        )
        v = changed(owner, mechanics={**terms, "disadvantaged_creature_types": ["Fey"]})
        v = Slice(
            v.nodes,
            [
                {**e, "role": "fey_saving_throw"}
                if e["subject"] == owner and e.get("role") == "construct_saving_throw"
                else e
                for e in v.edges
            ],
            g.evidence,
        )
    damage = step["damage"]
    expected = {**damage, "type_save": {**damage["type_save"], "type": "Fey"}}
    require(
        lower(indexed(v), key)["steps"] == [{**step, "damage": expected}],
        "type transfer",
    )
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-type-save.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-type-save.json",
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
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-type-save",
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
