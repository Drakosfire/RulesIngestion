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
from semantic_lifting import action_factory, attacks
from semantic_lifting.physical_bindings import bind
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.srd_program import Review, Slice
from semantic_lifting.temporary import extend as grants

DATA = portfolio.DATA.parent / "next_attack"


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
        "component_pools",
    ):
        raw = portfolio.successor(raw, json.loads(paths[k].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    graph = bind(
        graph, meta, json.loads(paths["bindings"].read_bytes()), Path(os.environ["M32"])
    )
    prior = extend(indexed(graph), portfolio.discover(graph, meta))
    prior = grants(indexed(graph), conditions(indexed(graph), prior))
    raw = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    graph = bind(
        graph, meta, json.loads(paths["bindings"].read_bytes()), Path(os.environ["M32"])
    )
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
        == "006b3412ee7e1191a3f8b61166e49cd9f829626e8e6b32436322436323152dd4",
        "revision 31 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    retained = sum(bool(routes) for routes, _ in prior.values())
    hit = "spell_guiding_bolt"
    save = "spell_vicious_mockery"
    require(
        retained == 33 and changed == {hit, save}, "portfolio drift " + str(changed)
    )
    for key, family in [(hit, "attack"), (save, "damage")]:
        require(family in found[key][0], str(found[key][1]))
    a = found[hit][0]["attack"]["steps"][0]
    b = found[save][0]["damage"]["steps"][0]["damage"]
    require(
        a["dice"] == 4
        and a["sides"] == 6
        and a["kind"] == "Radiant"
        and a["growth"] == {"basis": "slot", "base": 1, "increment": 1}
        and a["on_hit"]
        == {
            "kind": "next_attack",
            "mode": "advantage",
            "role": "defender",
            "until": "end_of_casters_next_turn",
        },
        "incoming attack",
    )
    require(
        b["ability"] == "wisdom"
        and b["damage_type"] == "Psychic"
        and b["sides"] == 6
        and b["growth"]["tiers"] == [(1, 1), (5, 2), (11, 3), (17, 4)]
        and b["on_failure"]
        == {
            "kind": "next_attack",
            "mode": "disadvantage",
            "role": "attacker",
            "until": "end_of_recipients_next_turn",
        },
        "outgoing attack",
    )
    negatives = exclusions(graph, hit, True) + exclusions(graph, save, False)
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


def exclusions(g, key, hit):
    (owner,) = g.links(key, "has_rule")
    lower = attacks.lower if hit else action_factory.lower
    original = g.nodes[owner]

    def changed(**fields):
        return Slice({**g.nodes, owner: {**original, **fields}}, g.edges, g.evidence)

    def reject(v):
        try:
            lower(indexed(v), key)
        except Review:
            return 1
        raise AssertionError("incomplete rule survived " + key)

    count = 0
    for ref in g.links(owner, "supported_by"):
        count += reject(
            Slice(g.nodes, g.edges, {k: v for k, v in g.evidence.items() if k != ref})
        )
    for edge in g.edges:
        if edge["subject"] == owner and edge["predicate"] == "uses_concept":
            count += reject(
                Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
            )
    for field in set(original) - {"id", "claim", "type"}:
        count += reject(
            Slice(
                {**g.nodes, owner: {k: v for k, v in original.items() if k != field}},
                g.edges,
                g.evidence,
            )
        )
    count += reject(
        Slice(
            g.nodes,
            [
                *g.edges,
                {
                    "subject": owner,
                    "predicate": "uses_concept",
                    "role": "unmodeled",
                    "object": "creature",
                },
            ],
            g.evidence,
        )
    )
    count += reject(changed(attack_role="attacker" if hit else "defender"))
    count += reject(changed(trigger="failed_save" if hit else "hit"))
    if hit:
        terms = original["mechanics"]
        count += reject(
            changed(mechanics={**terms, "deadline": "end_of_recipients_next_turn"})
        )
        altered = changed(mechanics={**terms, "base_d6": 5})
        left = lower(indexed(g), key)["steps"][0]
        right = lower(indexed(altered), key)["steps"][0]
        require(right == {**left, "dice": 5}, "independent dice")
    else:
        count += reject(changed(deadline="end_of_casters_next_turn"))
        count += reject(changed(perception="see"))
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "bindings": om / "Docs/Plans/RulesGraph/srd-evidence-bindings.json",
        "protocol": om / "Research/preflight/srd-next-attack.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-next-attack.json",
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
        "component_pools",
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-next-attack",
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
