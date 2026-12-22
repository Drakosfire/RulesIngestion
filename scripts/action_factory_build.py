"""Gate and build action requirements over existing reviewed programs."""

import argparse
import json
import os
import sys
from pathlib import Path

from scripts.damage_build import ROOT
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import revision, successor
from scripts.multitarget_build import run as parent
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/action_factory"
RELEASE = "cbbd18c252303d5f36a15e3d2a68aff92b70094487b860cbb264dbe350576798"


def run(archive, fixtures, out, score=False):
    om = Path(os.environ["OM"])
    re = Path(os.environ["RE"])
    buddy = Path(os.environ["B"]) / "src/application_state/combat_encounters"
    root = ROOT
    q = om / "Docs/Plans/RulesGraph"
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "archive": archive,
        "fixtures": fixtures,
        "protocol": om / "Research/preflight/action-factory.md",
        "damage": q / "srd-damage.json",
        "allocation": q / "srd-mitigation.json",
        "reader": root / "semantic_lifting/decision_graph.py",
        "baseline": root / "scripts/mitigation_build.py",
        "lifecycle": root / "semantic_lifting/lifecycle.py",
        "pins": re / "src/lifecycle.in",
        "subscriptions": q / "srd-concentration.json",
        "parent": root / "scripts/concentration_build.py",
        "triggers": re / "src/lifecycle/subscriptions.in",
        "actors": buddy / "types.py",
        "effects": buddy / "effects.py",
        "life": root / "scripts/death_build.py",
        "life_pin": re / "src/lifecycle/subscriptions/life.in",
        "death": q / "srd-death.json",
        "patch": q / "srd-applicability.json",
        "builder": root / "scripts/applicability_build.py",
        "selectors": re / "src/lifecycle/subscriptions/life/applicability.in",
        "projection": Path(os.environ["B"]) / "scripts/combat_actor_snapshot.py",
        "composition": q / "srd-interactions.json",
        "prior": root / "scripts/interactions_build.py",
        "rolls": re / "src/lifecycle/subscriptions/life/applicability/interactions.in",
        "timing": Path(os.environ["B"]) / "scripts/combat_interactions.py",
        "batch": root / "scripts/multitarget_build.py",
        "batch_pin": re
        / "src/lifecycle/subscriptions/life/applicability/interactions/multitarget.in",
        "schema": Path(os.environ["SC"]),
        "live": Path(os.environ["B"])
        / "apps/live_control_server/services/staged_save.json",
        "grants": root / "semantic_lifting/derive.py",
        "amount": re / "src/damage/allocation.in",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    records = []
    snapshots = {}

    def construct():
        from scripts.action_factory_cases import cases
        from scripts.lifecycle_build import renamed
        from scripts.multitarget_cases import snapshots as load_snapshots
        from semantic_lifting.action_factory import compile_factory

        parent(archive, fixtures, out)

        def read(key):
            return json.loads((out / (key + ".json")).read_bytes())

        batch = read("multitarget")
        life = read("sleep")
        require(
            [batch["canonical_sha256"]] == json.loads(paths["batch_pin"].read_bytes()),
            "batch",
        )
        raw = archive.read_bytes()
        for key in (
            "damage",
            "mitigation",
            "concentration",
            "death",
            "applicability",
            "interactions",
        ):
            patch = json.loads((q / f"srd-{key}.json").read_bytes())
            raw = successor(raw, patch)
        require(digest(raw) == RELEASE, "revision 11")
        g, m = project(raw, descriptor(raw))
        rev = digest(
            revision().encode()
            + (root / "semantic_lifting/action_factory.py").read_bytes()
        )

        def build(graph):
            return compile_factory(graph, m, batch, life, rev)

        art = build(g)
        negative = 0
        for spec in art["decision"]["routes"]:
            for src, pred, dest, role in spec["edges"]:
                if pred not in ("deals_damage", "turn_limit") and role not in (
                    "save_ability",
                    "eligible_target",
                    "distribution",
                ):
                    continue
                bad = Slice(
                    g.nodes,
                    [
                        e
                        for e in g.edges
                        if (
                            e["subject"],
                            e["predicate"],
                            e["object"],
                            e.get("role", ""),
                        )
                        != (src, pred, dest, role)
                    ],
                    g.evidence,
                )
                try:
                    build(bad)
                except Review:
                    negative += 1
                else:
                    raise Review("lost role accepted")
        keys = [r["id"] for r in art["decision"]["routes"]]
        records.extend(cases(g, fixtures, json.loads(paths["live"].read_bytes()), keys))
        snapshots.update(load_snapshots())
        require(
            digest(canonical(snapshots))
            == "1325a5b4106c9f546cd5cc8d2e02565103040783e05840c2dee90cda1a164b5d",
            "combat drift",
        )
        require(
            digest(canonical(records))
            == "364d46cfcbc11c246eefe9a579557e0319d874888a733e492526242be9f95600",
            "actor drift",
        )
        from semantic_lifting.damage import compile_damage
        from semantic_lifting.multitarget import compile_batch

        # Add an opaque sibling in a separate synthetic projection. Recompile
        # both parent operators rather than editing a signed program.
        original = keys[0]
        names = {
            original: "opaque-action",
            **{
                k: "opaque-rule-" + str(i)
                for i, k in enumerate(sorted(g.links(original, "has_rule")))
            },
        }
        copy = renamed(g, names)
        extra = set(names.values())
        clone = Slice(
            {**g.nodes, **{k: copy.nodes[k] for k in extra}},
            g.edges + [e for e in copy.edges if e["subject"] in extra],
            g.evidence,
        )
        synthetic = {
            **m,
            "review": {
                "disposition": "approved",
                "scope": "synthetic identity control only",
            },
        }
        sibling = compile_damage(clone, synthetic, "opaque-action", rev)
        shifted = compile_batch(
            clone,
            synthetic,
            [read(k) for k in keys[:-1]] + [sibling],
            read("interactions"),
            rev,
        )
        transfer = compile_factory(clone, synthetic, shifted, life, rev)
        require(len(transfer["decision"]["routes"]) == len(keys) + 1, "missing sibling")
        for key, obj in [("factory", art), ("transfer", transfer)]:
            (out / (key + ".json")).write_bytes(canonical(obj))
        print("pins", art["canonical_sha256"], transfer["canonical_sha256"])
        print("facts", digest(canonical(records)), "omissions", negative)
        return {
            "artifacts": 2,
            "vectors": len(keys),
            "negative": negative,
            "occurrences": len(records),
            "families": len({r["steps"][0]["op"] for r in art["decision"]["routes"]}),
            "evidence": len(art["evidence"]["units"]),
        }

    with gate.experiment(
        "srd-action-factory",
        DATA / "plan.json",
        archive,
        {"inputs": "reviewed", "consumer": "factory"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if score:
            from scripts.action_factory_replay import replay

            replay(out, records, snapshots)
        print(receipt.stem if out else "validated")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.score and not args.out:
        parser.error("--score requires --out")
    run(args.archive, args.fixtures, args.out, args.score)
