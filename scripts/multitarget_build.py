"""Gate and build simultaneous cast policies over existing reviewed programs."""

import argparse
import json
import os
import sys
from pathlib import Path

from scripts.damage_build import ROOT
from scripts.h4_transfer import descriptor
from scripts.interactions_build import run as parent
from scripts.lifecycle_build import revision, successor
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/multitarget"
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
        "protocol": om / "Research/preflight/multitarget.md",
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
        "amount": re / "src/damage/allocation.in",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    cases = {}

    def construct():
        from scripts.multitarget_cases import snapshots
        from semantic_lifting.multitarget import compile_batch

        parent(archive, fixtures, out)

        def read(key):
            return json.loads((out / (key + ".json")).read_bytes())

        rolls = read("interactions")
        require(
            [rolls["canonical_sha256"]] == json.loads(paths["rolls"].read_bytes()),
            "composition pin",
        )
        programs = [
            read(k)
            for k in (
                "spell_acid_splash",
                "spell_circle_of_death",
                "spell_inflict_wounds",
            )
        ]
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
            + (root / "semantic_lifting/multitarget.py").read_bytes()
        )

        def compile_graph(graph):
            return compile_batch(graph, m, programs, rolls, rev)

        art = compile_graph(g)
        edges = [
            e
            for e in g.edges
            if e.get("role") == "distribution"
            and any(
                e["subject"] in g.links(p["rule_id"], "deals_damage") for p in programs
            )
        ]
        require(len(edges) == 2, "distribution")
        negative = 0
        for edge in edges:
            bad = Slice(
                g.nodes,
                [e for e in g.edges if not all(e.get(k) == v for k, v in edge.items())],
                g.evidence,
            )
            try:
                compile_graph(bad)
            except Review:
                negative += 1
            else:
                raise Review("missing binding accepted")

        cases.update(snapshots())
        require(
            digest(canonical(cases))
            == "1325a5b4106c9f546cd5cc8d2e02565103040783e05840c2dee90cda1a164b5d",
            "snapshot drift",
        )

        print("snapshots", digest(canonical(cases)), "policy", art["canonical_sha256"])
        (out / "multitarget.json").write_bytes(canonical(art))
        return {
            "artifacts": len(programs),
            "vectors": len(art["decision"]["routes"]),
            "negative": negative,
            "distributions": len(edges),
            "snapshots": len(cases),
            "evidence": len(art["evidence"]["units"]),
        }

    with gate.experiment(
        "srd-multitarget",
        DATA / "plan.json",
        archive,
        {"inputs": "reviewed", "consumer": "multitarget"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if score:
            from scripts.multitarget_replay import replay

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
        parser.error("--score requires --out")
    run(args.archive, args.fixtures, args.out, args.score)
