"""Gate and build typed damage subscriptions over existing reviewed programs."""

import argparse
import json
import os
import sys
from pathlib import Path
from zipfile import ZipFile

from scripts.damage_build import ROOT
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import revision, successor
from scripts.mitigation_build import run as allocate
from semantic_lifting.concentration import compile_subscription
from semantic_lifting.decision_graph import project
from semantic_lifting.lifecycle import compile_effect
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/concentration"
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
        "protocol": om / "Research/preflight/concentration.md",
        "damage": q / "srd-damage.json",
        "allocation": q / "srd-mitigation.json",
        "reader": root / "semantic_lifting/decision_graph.py",
        "baseline": root / "scripts/mitigation_build.py",
        "lifecycle": root / "semantic_lifting/lifecycle.py",
        "pins": re / "src/lifecycle.in",
        "amount": re / "src/damage/allocation.in",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    vectors = []
    files = {}

    def construct():
        with ZipFile(fixtures) as z:
            packet = json.loads(
                z.read("rules_graph/srd-damage-concentration-outcomes.json")
            )
            vectors.extend(row for case in packet["cases"] for row in case["replay"])
        require(len(vectors) == 7, "reviewed vector count")
        allocate(archive, fixtures, out)
        policy = json.loads((out / "allocation.json").read_bytes())
        require(
            [policy["canonical_sha256"]] == json.loads(paths["amount"].read_bytes()),
            "allocation drift",
        )
        raw = archive.read_bytes()
        g, m = project(raw, descriptor(raw))
        pins = json.loads(paths["pins"].read_text().replace(",\n]", "]"))
        for key in ("sleep", "spell_hideous_laughter"):
            a = compile_effect(g, m, key, revision())
            require(a["canonical_sha256"] in pins, "effect drift")
            files[key] = a
        for name in ("damage", "mitigation", "concentration"):
            raw = successor(raw, json.loads((q / f"srd-{name}.json").read_bytes()))
        require(digest(raw) == RELEASE, "successor")
        g, m = project(raw, descriptor(raw))
        rev = digest(
            revision().encode()
            + (root / "semantic_lifting/concentration.py").read_bytes()
        )

        def compile_graph(graph):
            return compile_subscription(graph, m, list(files.values()), policy, rev)

        art = compile_graph(g)
        negative = 0
        for role in (
            "damage_policy",
            "rounding",
            "comparison",
            "save_ability",
            "damage_check",
            "incapacity_evidence",
        ):
            bad = Slice(
                g.nodes, [e for e in g.edges if e.get("role") != role], g.evidence
            )
            try:
                compile_graph(bad)
            except Review:
                negative += 1
            else:
                raise Review("incomplete binding accepted")
        files["subscriptions"] = art
        modes = {
            b["kind"]
            for b in art["decision"]["routes"][0]["steps"][0]["programs"].values()
        }
        require(modes == {"stop", "repeat"}, "missing behavior")
        return {
            "policy": 1,
            "vectors": len(vectors),
            "artifacts": len(files),
            "evidence": len(art["evidence"]["units"]),
            "negative": negative,
            "recipient_modes": len(modes),
        }

    with gate.experiment(
        "srd-concentration",
        DATA / "plan.json",
        archive,
        {"inputs": "reviewed", "consumer": "subscriptions"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if out:
            for key, art in files.items():
                (out / (key + ".json")).write_bytes(canonical(art))
            if score:
                from scripts.concentration_replay import replay

                replay(out, vectors)
            print(receipt.stem, files["subscriptions"]["canonical_sha256"])
        else:
            print("validated")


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
