"""Measure one target-count operator on the existing revision 34 graph."""

import csv
import json
import os
import sys
from pathlib import Path

from scripts import reaction_eligibility as prior
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.reviewed import Review, canonical, require
from semantic_lifting.srd_program import Slice
from semantic_lifting.target_scaling import ceiling, project


def discover(graph, roots):
    found, held = {}, {}
    for key in sorted(roots):
        try:
            found[key] = project(graph, key)
        except Review as exc:
            held[key] = str(exc)
    return found, held


def reject(fn, *args):
    try:
        fn(*args)
    except Review:
        return 1
    raise AssertionError("missing rejection")


def compare(paths, state, *, observe=None):
    snapshots = []
    metrics = prior.paired(
        paths, state, observe=lambda graph, units: snapshots.append((graph, units))
    )
    ((graph, units),) = snapshots
    if observe is not None:
        observe(graph, units)
    g = indexed(graph)
    roots = state["routes"]
    found, held = discover(g, roots)
    names = {key: f"opaque-{i}" for i, key in enumerate(sorted(roots))}
    other = renamed(graph, names)
    for name in names.values():
        other.nodes[name]["name"] = name
    alt, _ = discover(indexed(other), names.values())
    require(set(alt) == {names[k] for k in found}, "alias inventory")
    # Scoring only. These series never participate in discovery.
    three = [3, 4, 5, 6, 7, 8, 9, 10, 11]
    one = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    expected = {
        "spell_bane": three,
        "spell_bless": three,
        "spell_jump": one,
        "spell_longstrider": one,
        "spell_blindness_deafness": one[:-1],
        "spell_invisibility": one[:-1],
        "spell_spider_climb": one[:-1],
    }
    require(found.keys() == expected.keys(), "target inventory")
    levels = negatives = 0
    for k, profile in found.items():
        base = profile["base_slot"]
        require(
            [ceiling(profile, i) for i in range(base, 10)] == expected[k],
            "wrong counts",
        )
        for rule in g.links(k, "has_rule"):
            extra = {"subject": "foreign", "predicate": "has_rule", "object": rule}
            negatives += reject(
                project, Slice(g.nodes, [*g.edges, extra], g.evidence), k
            )
        trimmed = [
            e
            for e in g.edges
            if not (
                e["subject"] in profile["policy_links"]
                and e["predicate"] == "uses_concept"
                and e["object"] == "spell_higher_slot_level"
            )
        ]
        negatives += reject(project, Slice(g.nodes, trimmed, g.evidence), k)
        for slot in range(base, 10):
            count = ceiling(profile, slot)
            require(count == ceiling(alt[names[k]], slot), "alias count")
            levels += 1
        for slot in [base - 1, 10, True, 2.0]:
            negatives += reject(ceiling, profile, slot)
        for owner in profile["proof"]:
            edges = [
                e
                for e in graph.edges
                if not (e["subject"] == owner and e["predicate"] == "supported_by")
            ]
            negatives += reject(project, Slice(g.nodes, edges, g.evidence), k)
        for field in ("base_slot", "base_targets", "extra_targets_per_slot"):
            owners = [
                x
                for x in profile["proof"]
                if x + ".mechanics." + field in profile["fields"]
            ]
            (owner,) = owners
            for bad in (None, True, 0, -1):
                node = dict(g.nodes[owner])
                data = node["mechanics"].copy()
                if bad is None:
                    del data[field]
                else:
                    data[field] = bad
                node["mechanics"] = data
                negatives += reject(
                    project, Slice({**g.nodes, owner: node}, g.edges, g.evidence), k
                )
            conflict = next(
                x for x in sorted({k, *g.links(k, "has_rule")}) if x != owner
            )
            duplicate = dict(g.nodes[conflict])
            duplicate["mechanics"] = {**duplicate.get("mechanics", {}), field: 99}
            negatives += reject(
                project, Slice({**g.nodes, conflict: duplicate}, g.edges, g.evidence), k
            )
    rows = list(csv.DictReader(paths["audit"].read_text().splitlines()))
    candidates = {
        r["spell"]
        for r in rows
        if "mechanics.extra_targets_per_slot" in r["field_inventory"].split()
    }
    require(set(found) <= candidates and len(candidates) == 15, "unexpected candidates")
    state.update(scales=found, gaps={k: held[k] for k in candidates - found.keys()})
    print("gaps", state["gaps"], flush=True)
    return dict(
        metrics,
        scales=len(found),
        levels=levels,
        renamed=len(alt),
        rejections=negatives,
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    family = "srd-target-scaling"
    paths = prior.inputs(om, Path(sys.argv[1]))
    paths["reaction_protocol"] = paths["protocol"]
    paths["protocol"] = om / "Research/preflight" / (family + ".md")
    paths["reaction_compiler"] = prior.portfolio.ROOT / "semantic_lifting/reaction.py"
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        family,
        prior.DATA.parent / "target_scaling/plan.json",
        paths["archive"],
        {"graph": "successor", "selection": "portfolio", "target_scaling": "typed"},
        frozen,
        construct=lambda: compare(paths, state),
    ) as receipt:
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")
        with Path(sys.argv[2]).open("xb") as out:
            out.write(canonical(state))
        print(receipt.stem, json.loads(receipt.read_bytes())["measurements"])


if __name__ == "__main__":
    main()
