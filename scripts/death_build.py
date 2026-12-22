"""Gate and build life transitions over existing reviewed programs."""

import argparse
import json
import os
import sys
from pathlib import Path
from zipfile import ZipFile

from scripts.concentration_build import run as parent
from scripts.damage_build import ROOT
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import revision, successor
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/death"
RELEASE = "0c87d140491e8d0bd960a938a44379ebac1d8a7d85d131005ab0c862ed92d0ea"


def run(archive, fixtures, out, score=False):
    om = Path(os.environ["OM"])
    re = Path(os.environ["RE"])
    root = ROOT
    q = om / "Docs/Plans/RulesGraph"
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "archive": archive,
        "fixtures": fixtures,
        "protocol": om / "Research/preflight/death.md",
        "damage": q / "srd-damage.json",
        "allocation": q / "srd-mitigation.json",
        "reader": root / "semantic_lifting/decision_graph.py",
        "baseline": root / "scripts/mitigation_build.py",
        "lifecycle": root / "semantic_lifting/lifecycle.py",
        "pins": re / "src/lifecycle.in",
        "subscriptions": q / "srd-concentration.json",
        "parent": root / "scripts/concentration_build.py",
        "triggers": re / "src/lifecycle/subscriptions.in",
        "amount": re / "src/damage/allocation.in",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    vectors = []

    def construct():
        from semantic_lifting.death import compile_life

        with ZipFile(fixtures) as z:
            packet = json.loads(
                z.read("rules_graph/srd-damage-concentration-outcomes.json")
            )
            vectors.extend(row for case in packet["cases"] for row in case["replay"])
        require(len(vectors) == 7, "controls")
        parent(archive, fixtures, out)
        subscription = json.loads((out / "subscriptions.json").read_bytes())
        require(
            [subscription["canonical_sha256"]]
            == json.loads(paths["triggers"].read_bytes()),
            "parent",
        )
        raw = archive.read_bytes()
        for name in ("damage", "mitigation", "concentration"):
            raw = successor(raw, json.loads((q / f"srd-{name}.json").read_bytes()))
        require(digest(raw) == RELEASE, "revision 8")
        patch = json.loads((q / "srd-death.json").read_bytes())
        raw = successor(raw, patch)
        require(
            digest(raw)
            == "fa9db71575732900a05db1f1ea673e733e76eefa2b40b00d676aedd142d47756",
            "revision 9",
        )
        g, m = project(raw, descriptor(raw))
        rev = digest(
            revision().encode() + (root / "semantic_lifting/death.py").read_bytes()
        )
        art = compile_life(g, m, subscription, rev)
        negative = 0
        for edge in patch["edges"]:
            bad = Slice(
                g.nodes,
                [e for e in g.edges if not all(e.get(k) == v for k, v in edge.items())],
                g.evidence,
            )
            try:
                compile_life(bad, m, subscription, rev)
            except Review:
                negative += 1
            else:
                raise Review("unused relationship " + str(edge))
        (out / "life.json").write_bytes(canonical(art))
        print("release", digest(raw), "policy", art["canonical_sha256"])
        return {
            "policy": 1,
            "vectors": len(vectors),
            "artifacts": 2,
            "evidence": len(art["evidence"]["units"]),
            "negative": negative,
            "routes": len(art["decision"]["routes"]),
        }

    with gate.experiment(
        "srd-death",
        DATA / "plan.json",
        archive,
        {"inputs": "reviewed", "consumer": "life"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if score:
            from scripts.death_replay import replay

            replay(out, fixtures, vectors)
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
