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
from semantic_lifting.cleanse import lower
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as conditions
from semantic_lifting.srd_program import Review, Slice
from semantic_lifting.temporary import extend as grants

DATA = portfolio.DATA.parent / "cleanse"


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
        == "10170a3f37eb33d53b50fbca3f5363155f77bd7337bd0c61ca7644680e994484",
        "revision 26 proof drift",
    )
    inventory = {
        row["spell"] for row in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(inventory) == 339 and inventory == prior.keys() == found.keys(),
        "inventory",
    )
    changed = {key for key in found if found[key] != prior[key]}
    expected = {"spell_heal", "spell_lesser_restoration"}
    require(
        changed == expected and all(set(found[k][0]) == {"recovery"} for k in expected),
        str(changed) + str([found[k][1] for k in expected]),
    )
    retained = sum(bool(routes) for routes, _ in prior.values())
    require(retained == 24, "lost prior")
    names = {k: f"opaque-{i}" for i, k in enumerate(found)}
    other = renamed(graph, names)
    for n in names.values():
        other.nodes[n]["name"] = n
    alias = extend(indexed(other), {n: ({}, {}) for n in names.values()})
    require(
        {names[k] for k, (routes, _) in found.items() if "recovery" in routes}
        == {n for n, (routes, _) in alias.items() if routes},
        "alias inventory",
    )
    negatives = 0
    for k in expected:
        route = found[k][0]["recovery"]
        (step,) = route["steps"]
        require(alias[names[k]][0]["recovery"]["steps"] == [step], "identity")
        heal = k == "spell_heal"
        require(
            step["target"] == "single"
            and step["price"] == step["turn_limit"] == 1
            and step["level"] == (6 if heal else 2)
            and step["range"] == ("60 feet" if heal else "Touch")
            and step["visible"] is heal
            and step["casting_time"] == ("Action" if heal else "Bonus Action")
            and step["removal"]
            == {
                "mode": "all" if heal else "one",
                "names": sorted(
                    ["Blinded", "Deafened", "Poisoned"]
                    + ([] if heal else ["Paralyzed"])
                ),
            }
            and (
                (step.get("flat"), step.get("increment"))
                == ((70, 10) if heal else (None, None))
            ),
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
    owner = next(iter(g.links(key, "ends_conditions")))

    def reject(v):
        try:
            lower(indexed(v), key)
        except Review:
            return 1
        raise AssertionError("incomplete removal survived")

    def change(k, **kw):
        return Slice({**g.nodes, k: {**g.nodes[k], **kw}}, g.edges, g.evidence)

    count = 0
    for edge in g.edges:
        if (
            edge["subject"] == key
            and edge["predicate"]
            in ("ends_conditions", "has_rule", "restores_hit_points")
        ) or (edge["subject"] == owner and edge.get("role")):
            count += reject(
                Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
            )
    mode = step["removal"]["mode"]
    ids = g.links(
        owner,
        "uses_concept",
        "ends_condition" if mode == "all" else "choose_one_condition_to_end",
    )
    for i in ids:
        count += reject(change(i, label="Other"))
        count += reject(
            Slice(
                g.nodes,
                [
                    e
                    for e in g.edges
                    if not (e["subject"] == i and e["predicate"] == "supported_by")
                ],
                g.evidence,
            )
        )
    terms = g.nodes[owner]["mechanics"]
    for field in terms:
        count += reject(
            change(owner, mechanics={k: v for k, v in terms.items() if k != field})
        )
    count += reject(change(owner, mechanics={**terms, "unknown": 1}))
    count += reject(change(owner, requires_visibility=not step["visible"]))
    count += reject(change(key, range="Self"))
    count += reject(change(key, duration="1 minute"))
    count += reject(change(owner, recipients="chosen"))
    count += reject(change(owner, other_consequence=True))
    count += reject(
        Slice(
            g.nodes,
            g.edges
            + [
                {
                    "subject": owner,
                    "predicate": "uses_concept",
                    "role": "ends_condition"
                    if mode == "one"
                    else "choose_one_condition_to_end",
                    "object": next(iter(ids)),
                }
            ],
            g.evidence,
        )
    )
    if mode == "all":
        v = change(
            owner, mechanics={**terms, "base_healing": 30, "extra_healing_per_slot": 4}
        )
        require(
            lower(indexed(v), key)["steps"] == [{**step, "flat": 30, "increment": 4}],
            "quantity transfer",
        )
    else:
        count += reject(change(owner, mechanics={**terms, "maximum_removed": 2}))
    field = "removable" if mode == "one" else "conditions_ended"
    target = min(ids)
    labels = sorted(set(terms[field]) - {g.nodes[target]["label"]})
    v = change(owner, mechanics={**terms, field: labels})
    v = Slice(
        v.nodes,
        [e for e in g.edges if not (e["subject"] == owner and e["object"] == target)],
        g.evidence,
    )
    require(
        lower(indexed(v), key)["steps"]
        == [{**step, "removal": {"mode": mode, "names": labels}}],
        "membership transfer",
    )
    return count


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/srd-cleanse.md",
        "ignition": om / "Docs/Plans/RulesGraph/srd-ignition.json",
        "patch": om / "Docs/Plans/RulesGraph/srd-cleanse.json",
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
    ):
        paths[k] = paths["patch"].with_name("srd-" + k.replace("_", "-") + ".json")
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-cleanse",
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
