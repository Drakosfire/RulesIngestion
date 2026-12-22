"""Gate and build attack requirements over existing reviewed programs."""

import argparse
import json
import os
import sys
from pathlib import Path

from scripts.action_factory_build import run as parent
from scripts.damage_build import ROOT
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import revision, successor
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/attacks"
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
        "protocol": om / "Research/preflight/attacks.md",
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
        "factory": root / "scripts/action_factory_build.py",
        "catalog": re / "src/action_factory.in",
        "composer": root / "semantic_lifting/action_factory.py",
        "amount": re / "src/damage/allocation.in",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    cases = {}

    def construct():
        from scripts.attacks_cases import snapshots
        from semantic_lifting.attacks import compile_attacks

        parent(archive, fixtures, out)
        raw = archive.read_bytes()
        for key in (
            "damage",
            "mitigation",
            "concentration",
            "death",
            "applicability",
            "interactions",
        ):
            raw = successor(raw, json.loads((q / f"srd-{key}.json").read_bytes()))
        require(digest(raw) == RELEASE, "parent")
        patch = json.loads((q / "srd-attacks.json").read_bytes())
        raw = successor(raw, patch)
        require(
            digest(raw)
            == "ce39ad4d2a0b4a10ecabb2c250b58a3cb4103300cc26a497cc7783d311209bb8",
            "attack graph",
        )
        g, m = project(raw, descriptor(raw))
        rev = digest(
            revision().encode() + (root / "semantic_lifting/attacks.py").read_bytes()
        )
        keys = {e["subject"] for e in patch["edges"] if e["role"] == "attack_effect"}
        pin = json.loads((out / "interactions.json").read_bytes())["canonical_sha256"]

        def build(graph):
            return compile_attacks(graph, m, keys, pin, rev)

        art = build(g)
        negative = 0
        for edge in patch["edges"]:
            keep = [
                e
                for e in g.edges
                if any(
                    e.get(k) != edge[k]
                    for k in ("subject", "predicate", "object", "role")
                )
            ]
            try:
                build(Slice(g.nodes, keep, g.evidence))
            except Review:
                negative += 1
            else:
                raise Review(str(edge))
        cases.update(snapshots())
        require(
            digest(canonical(cases))
            == "bc488d8fa2f1cce47ab973b3cdcd73d56c53f0f549080da426c074a6f218b61d",
            "snapshot drift",
        )
        (out / "attacks.json").write_bytes(canonical(art))
        print(
            "attack pins", art["canonical_sha256"], digest(canonical(cases)), negative
        )
        return {
            "artifacts": 1,
            "vectors": len(keys),
            "profiles": len(cases),
            "scales": 3,
            "negative": negative,
            "evidence": len(art["evidence"]["units"]),
        }

    with gate.experiment(
        "srd-attacks",
        DATA / "plan.json",
        archive,
        {"inputs": "reviewed", "consumer": "attacks"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if score:
            from scripts.attacks_replay import replay

            replay(out, cases)
        print(receipt.stem if out else "validated")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.score and not args.out:
        parser.error("score requires out")
    run(args.archive, args.fixtures, args.out, args.score)
