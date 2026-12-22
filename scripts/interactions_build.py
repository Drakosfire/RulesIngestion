"""Gate and build interaction policies over existing reviewed programs."""

import argparse
import json
import os
import sys
from pathlib import Path

from scripts.applicability_build import run as parent
from scripts.damage_build import ROOT
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import revision, successor
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/interactions"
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
        "protocol": om / "Research/preflight/interactions.md",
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
        "amount": re / "src/damage/allocation.in",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    cases = {}
    vectors = []

    def construct():
        from zipfile import ZipFile

        from scripts.interactions_cases import snapshots
        from semantic_lifting.interactions import compile_interactions

        parent(archive, fixtures, out)
        artifacts = [
            json.loads((out / (key + ".json")).read_bytes())
            for key in ("selectors", "spell_acid_splash", "subscriptions")
        ]
        require(
            [artifacts[0]["canonical_sha256"]]
            == json.loads(paths["selectors"].read_bytes()),
            "selectors",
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
            + (root / "semantic_lifting/interactions.py").read_bytes()
        )

        def compile_graph(graph):
            return compile_interactions(graph, m, *artifacts, rev)

        art = compile_graph(g)

        negative = 0
        for edge in patch["edges"]:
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
        print("snapshot digest", digest(canonical(cases)))
        require(
            digest(canonical(cases))
            == "5def366ed0760aa32bdb94d1f4de0d06bb7fc9e32f1a5d0f1df349f3938c0cce",
            "snapshot drift",
        )
        with ZipFile(fixtures) as z:
            rows = json.loads(z.read("rules_graph/srd-spells-page106-outcomes.json"))[
                "spell_replay"
            ]
            vectors.extend(row for row in rows if row["kind"] == "overlap")
        require(len(vectors) == 9 and len(cases) == 10, "controls")
        (out / "interactions.json").write_bytes(canonical(art))
        print("release", digest(raw), "policy", art["canonical_sha256"])
        return {
            "artifacts": len(artifacts),
            "vectors": len(vectors),
            "negative": negative,
            "snapshots": len(cases),
            "contributions": len(
                art["decision"]["routes"][0]["steps"][0]["contributions"]
            ),
            "evidence": len(art["evidence"]["units"]),
        }

    with gate.experiment(
        "srd-interactions",
        DATA / "plan.json",
        archive,
        {"inputs": "reviewed", "consumer": "interactions"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if score:
            from scripts.interactions_replay import replay

            replay(out, cases, vectors)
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
