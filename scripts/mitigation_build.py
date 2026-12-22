"""Rebuild the pinned parent programs and one allocation policy."""

import argparse
import json
import os
import sys
from pathlib import Path
from zipfile import ZipFile

from scripts.damage_build import NATIVE, ROOT
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import renamed, revision, successor
from semantic_lifting.damage import compile_damage
from semantic_lifting.decision_graph import project
from semantic_lifting.mitigation import compile_policy
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/mitigation"
RELEASE = "61f436cbedab4474264982fcbf8927e4415c690d6d6dccaaf4fa644f67a2bff4"
SETS = [
    "page17-damage-fixtures",
    "page18-zero-hp-fixtures",
    "srd-damage-concentration-outcomes",
    "srd-zero-hp-buffer-outcomes",
]


def run(archive, fixtures, out, score=False):
    om = Path(os.environ["OM"])
    root = ROOT
    re = Path(os.environ["RE"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "archive": archive,
        "parent": om / "Docs/Plans/RulesGraph/srd-damage.json",
        "protocol": om / "Research/preflight/mitigation.md",
        "reader": root / "semantic_lifting/decision_graph.py",
        "compiler": root / "semantic_lifting/damage.py",
        "builder": root / "scripts/damage_build.py",
        "pins": re / "src/damage.in",
        "reference": root / "scripts/damage_replay.py",
        "fixtures": fixtures,
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    files = {}
    cases = {}

    def construct():
        with ZipFile(fixtures) as z:
            for key in SETS:
                data = json.loads(z.read("rules_graph/" + key + ".json"))
                for item in data if isinstance(data, list) else data["cases"]:
                    require(item["id"] not in cases, "duplicate fixture")
                    cases[item["id"]] = item
        raw = successor(archive.read_bytes(), json.loads(paths["parent"].read_bytes()))
        require(digest(raw) == NATIVE, "parent revision")
        g, meta = project(raw, descriptor(raw))
        rev = digest(revision().encode() + paths["compiler"].read_bytes())
        actions = sorted(
            {e["subject"] for e in g.edges if e["predicate"] == "deals_damage"}
        )
        for action in actions:
            files[action] = compile_damage(g, meta, action, rev)
        require(
            len(actions) == 3
            and sorted(a["canonical_sha256"] for a in files.values())
            == sorted(json.loads(paths["pins"].read_bytes())),
            "program drift",
        )
        raw = successor(
            raw,
            json.loads((paths["parent"].parent / "srd-mitigation.json").read_text()),
        )
        require(digest(raw) == RELEASE, "successor")
        g, meta = project(raw, descriptor(raw))
        rev = digest(
            rev.encode() + (root / "semantic_lifting/mitigation.py").read_bytes()
        )
        policy = compile_policy(g, meta, actions, rev)
        files["allocation"] = policy
        route = policy["decision"]["routes"][0]
        names = {n: f"opaque_{i}" for i, n in enumerate(sorted(route["proof"]))}
        alias = compile_policy(
            renamed(g, names), meta, [names[a] for a in actions], rev
        )
        require(
            alias["decision"]["routes"][0]["steps"] == route["steps"],
            "identity dependency",
        )
        bad = [
            Slice(g.nodes, [e for e in g.edges if e.get("role") != role], g.evidence)
            for role in [
                "stacking",
                "immunity",
                "damage_allocation_context",
                "bounds",
                "remainder",
            ]
        ]
        bad.append(Slice(g.nodes, g.edges, {}))
        for graph in bad:
            try:
                compile_policy(graph, meta, actions, rev)
            except Review:
                continue
            raise Review("accepted incomplete graph")
        return {
            "programs": len(actions),
            "fixtures": len(SETS),
            "policy": len(route["steps"]),
            "evidence": len(policy["evidence"]["units"]),
            "negative": len(bad),
        }

    with gate.experiment(
        "srd-mitigation",
        DATA / "plan.json",
        archive,
        {"input": "reviewed", "consumer": "allocation"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if out:
            out.mkdir()
            for key, art in files.items():
                (out / (key + ".json")).write_bytes(canonical(art))
            print(files["allocation"]["canonical_sha256"], receipt.stem)
            if score:
                from scripts.mitigation_replay import replay

                replay(out, cases)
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
