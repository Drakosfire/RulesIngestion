"""Build reviewed offline programs. The private archive never enters source control."""

import argparse
import json
import os
import sys
from pathlib import Path

from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import renamed, revision, successor
from semantic_lifting.damage import compile_damage
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evals/semantic_lifting/srd_effects/damage"
NATIVE = "9ea10f300f14a35540c9385639c368f0d67d731c0211aa4991b1b504bb7b4583"


def admission(parent, construct=None):
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "native": parent,
        "protocol": om / "Research/preflight/save-damage.md",
        "reader": ROOT / "semantic_lifting/decision_graph.py",
        "successor": ROOT / "scripts/lifecycle_build.py",
        "proof": ROOT / "semantic_lifting/derive.py",
    }
    return gate.experiment(
        "srd-save-damage",
        DATA / "plan.json",
        parent,
        {"graph": "native5", "consumer": "damage"},
        {k: gate.digest(p) for k, p in paths.items()},
        check=construct is None,
        construct=construct,
    )


def build(parent, folder, score=False):
    output = {}

    def construct():
        patch = json.loads(
            (
                Path(os.environ["OM"]) / "Docs/Plans/RulesGraph/srd-damage.json"
            ).read_text()
        )
        raw = successor(parent.read_bytes(), patch)
        require(digest(raw) == NATIVE, "unexpected successor")
        g, meta = project(raw, descriptor(raw))
        rev = digest(
            revision().encode() + (ROOT / "semantic_lifting/damage.py").read_bytes()
        )
        keys = sorted(
            {e["subject"] for e in g.edges if e["predicate"] == "deals_damage"}
        )
        require(len(keys) == 3, "cohort")
        bases = set()
        results = set()
        negative = 0
        for i, key in enumerate(keys):
            art = compile_damage(g, meta, key, rev)
            output[key] = art
            route = art["decision"]["routes"][0]
            step = route["steps"][0]
            bases.add(step["growth"]["basis"])
            results.add(step["success"]["kind"])
            aliases = {
                k: f"anonymous_{i}_{j}"
                for j, k in enumerate(sorted({key} | g.links(key, "has_rule")))
            }
            alias = compile_damage(renamed(g, aliases), meta, aliases[key], rev)
            require(
                alias["decision"]["routes"][0]["steps"] == route["steps"],
                "identity dependency",
            )
            effect = next(iter(g.links(key, "deals_damage")))
            unit = route["proof"][effect][0]
            incomplete = Slice(
                g.nodes, g.edges, {k: v for k, v in g.evidence.items() if k != unit}
            )
            try:
                compile_damage(incomplete, meta, key, rev)
            except Review:
                negative += 1
            else:
                raise Review("accepted missing evidence")
            for field, value in [
                ("successful_save", None),
                ("mechanics", dict(g.nodes[effect]["mechanics"], save="contradiction")),
            ]:
                node = {**g.nodes[effect], field: value}
                bad = Slice({**g.nodes, effect: node}, g.edges, g.evidence)
                try:
                    compile_damage(bad, meta, key, rev)
                except Review:
                    negative += 1
                else:
                    raise Review("accepted damaged input")
        require(
            bases == {"character", "slot"} and results == {"none", "floor"},
            "no transfer",
        )
        return {
            "physical": sum(len(a["evidence"]["units"]) for a in output.values()),
            "programs": len(output),
            "scaling": len(bases),
            "policies": len(results),
            "renamed": len(keys),
            "negative": negative,
        }

    with admission(parent, construct) as receipt:
        folder.mkdir()
        for key, art in output.items():
            (folder / (key + ".json")).write_bytes(canonical(art))
            print(
                key, art["canonical_sha256"], art["decision"]["routes"][0]["steps"][0]
            )
        if score:
            from scripts.damage_replay import replay

            replay(folder)
        print(receipt.stem)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.score and not args.out:
        parser.error("--score requires --out")
    if args.out:
        build(args.archive, args.out, args.score)
    else:
        with admission(args.archive):
            print("validated")
