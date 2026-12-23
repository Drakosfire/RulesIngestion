"""Gated portfolio probe. Usage: python -m scripts.spell_projection A Z REF [--out FRESH]."""

import argparse
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import successor
from scripts.projection_probe import controls, discover
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import canonical, digest, require

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evals/semantic_lifting/srd_effects/projection"
PATCHES = [
    "damage",
    "mitigation",
    "concentration",
    "death",
    "applicability",
    "interactions",
    "attacks",
]


def inputs(om, root, re, buddy, archive, fixture, ref):
    q = om / "Docs/Plans/RulesGraph"
    paths = {
        "archive": archive,
        "fixtures": fixture,
        "protocol": om / "Research/preflight/spell-projection.md",
        "inventory": root
        / "evals/semantic_lifting/srd_effects/spell_coverage/results/spells.csv",
        "live": buddy / "apps/live_control_server/services/staged_save.json",
        "host": buddy / "apps/live_control_server/services/attack_bundle/catalog.json",
        "ui": buddy / "apps/live-control-ui/src/combat/attackCatalog.json",
    }
    for key in PATCHES:
        paths[key] = q / f"srd-{key}.json"
    for folder, names in [
        (
            "semantic_lifting",
            "action_factory attacks damage derive lifecycle reviewed decision_graph srd_program",
        ),
        (
            "scripts",
            "h4_transfer lifecycle_build action_factory_cases action_factory_replay attacks_cases attacks_replay multitarget_cases multitarget_replay h4_replay",
        ),
    ]:
        for name in names.split():
            paths[f"{folder}/{name}"] = root / folder / (name + ".py")
    for name in (
        "action_factory",
        "lifecycle",
        "damage",
        "lifecycle/subscriptions/life/applicability/interactions/attacks",
    ):
        paths[name + ".in"] = re / "src" / (name + ".in")
    for path in sorted(ref.glob("*.json")):
        paths["controls/" + path.name] = path
    return paths


def inventory(found, rows):
    old = {r["spell"]: r for r in rows}
    require(
        len(rows) == len(old) == 339 and found.keys() == old.keys(), "inventory drift"
    )
    return old


def compare(found, books):
    matches = {}
    seen = set()
    for book, artifact in books.items():
        for route in artifact["decision"]["routes"]:
            key = route["id"]
            require(key not in seen, "duplicate control")
            seen.add(key)
            require(len(route["steps"]) == 1, "unmodeled additional step")
            routes = found[key][0]
            if routes:
                family, generated = next(iter(routes.items()))
                require((family == "attack") == (book == "attacks"), "wrong evaluator")
                # Only the prior release's downstream artifact address is metadata.
                step = dict(route["steps"][0])
                if book == "factory":
                    step.pop("program")
                require(
                    canonical({**route, "steps": [step]}) == canonical(generated),
                    "route or proof drift " + key,
                )
                matches[key] = book
            else:
                matches[key] = "lost"
    return matches


def rebuild(artifact, found):
    """Link discovered routes into the reviewed envelope without changing admission."""
    rows = []
    for prior in artifact["decision"]["routes"]:
        (generated,) = found[prior["id"]][0].values()
        (step,) = generated["steps"]
        if "program" in prior["steps"][0]:
            step = {**step, "program": prior["steps"][0]["program"]}
        rows.append({**generated, "steps": [step]})
    output = {**artifact, "decision": {**artifact["decision"], "routes": rows}}
    require(canonical(output) == canonical(artifact), "rebuilt artifact differs")
    return canonical(output)


def construct(paths, state):
    raw = paths["archive"].read_bytes()
    for patch in PATCHES:
        raw = successor(raw, json.loads(paths[patch].read_bytes()))
    require(
        digest(raw)
        == "ce39ad4d2a0b4a10ecabb2c250b58a3cb4103300cc26a497cc7783d311209bb8",
        "release",
    )
    g, m = project(raw, descriptor(raw))
    found = discover(g, m)
    opaque, omissions = controls(g, m, found)
    with paths["inventory"].open() as source:
        rows = list(csv.DictReader(source))
    old = inventory(found, rows)
    try:
        inventory(found, rows[:-1])
    except ValueError:
        pass
    else:
        raise ValueError("missing spell accepted")
    state.update(graph=g, found=found, old=old)
    return {
        "graph_nodes": len(g.nodes),
        "evidence": len(g.evidence),
        "compiler_attempts": 3 * len(found),
        "spells": len(found),
        "opaque": opaque,
        "omissions": omissions,
        "inventory_negative": 1,
    }


def replay(paths, out, books, graph, found):
    from scripts import (
        action_factory_cases,
        action_factory_replay,
        attacks_cases,
        attacks_replay,
        multitarget_cases,
    )

    for key, path in paths.items():
        if key.startswith("controls/"):
            (out / path.name).write_bytes(path.read_bytes())
    for book, artifact in books.items():
        # Never run a retained route in place of a failed projection.
        (out / (book + ".json")).write_bytes(rebuild(artifact, found))
    keys = [r["id"] for r in books["factory"]["decision"]["routes"]]
    records = action_factory_cases.cases(
        graph, paths["fixtures"], json.loads(paths["live"].read_bytes()), keys
    )
    snapshots = multitarget_cases.snapshots()
    cases = attacks_cases.snapshots()
    require(
        digest(canonical(records))
        == "364d46cfcbc11c246eefe9a579557e0319d874888a733e492526242be9f95600",
        "actor drift",
    )
    require(
        digest(canonical(snapshots))
        == "1325a5b4106c9f546cd5cc8d2e02565103040783e05840c2dee90cda1a164b5d",
        "combat drift",
    )
    require(
        digest(canonical(cases))
        == "bc488d8fa2f1cce47ab973b3cdcd73d56c53f0f549080da426c074a6f218b61d",
        "attack drift",
    )
    action_factory_replay.replay(out, records, snapshots)
    attacks_replay.replay(out, cases)


def report(paths, out, graph, found, old):
    books = {
        k: json.loads(paths["controls/" + k + ".json"].read_bytes())
        for k in ["factory", "attacks"]
    }
    matches = compare(found, books)
    require(
        paths["ui"].read_bytes() == paths["host"].read_bytes(),
        "different host catalogs",
    )
    catalog = json.loads(paths["host"].read_bytes())
    require(
        catalog["pin"] == books["attacks"]["canonical_sha256"], "different attack pin"
    )
    host = {r["action"] for r in catalog["rows"]}
    out.mkdir()
    rows = []
    for key, (routes, errors) in found.items():
        baseline = old[key]
        family = next(iter(routes), "")
        route = routes.get(family)
        name = graph.nodes[key].get("name") or baseline["name"]
        status = family or (
            "lifecycle only"
            if "selection" in errors
            else "initial only"
            if "effect" in errors
            else "held"
        )
        row = {
            "spell": key,
            "name": name,
            "level": graph.nodes[key].get("level"),
            "status": status,
            "control": matches.get(key, "new" if family else ""),
            "attack_catalog": int(key in host),
            "route_sha256": digest(canonical(route)) if route else "",
            "needs": baseline["needs"],
            "pages": baseline["pages"],
            "anchor_only": baseline["anchor_only"],
            "mixed_refs": baseline["mixed_refs"],
            "prior_initial": baseline["initial"],
            "prior_lifecycle": baseline["lifecycle"],
        }
        for stage in ("attack", "damage", "initial", "effect", "selection"):
            row[stage + "_hold"] = errors.get(stage, "")
        rows.append(row)
    require("lost" not in matches.values(), "prior route lost")
    replay(paths, out, books, graph, found)
    with (out / "projection.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print(Counter(r["status"] for r in rows), Counter(matches.values()))
    print("matrix", digest((out / "projection.csv").read_bytes()))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "fixture", "ref"):
        ap.add_argument(name, type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = inputs(
        om,
        ROOT,
        Path(os.environ["RE"]),
        Path(os.environ["B"]),
        args.archive,
        args.fixture,
        args.ref,
    )
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        "srd-spell-projection",
        DATA / "plan.json",
        args.archive,
        {"mechanics": "reviewed", "selection": "portfolio"},
        frozen,
        check=args.out is None,
        construct=lambda: construct(paths, state),
    ) as receipt:
        print(receipt.stem if receipt else "validated", flush=True)
        if args.out:
            report(paths, args.out, **state)
            require(
                frozen == {k: gate.digest(p) for k, p in paths.items()},
                "inputs changed",
            )


if __name__ == "__main__":
    main()
