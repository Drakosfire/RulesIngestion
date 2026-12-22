"""Gate and build actor applicability over existing reviewed programs."""

import argparse
import json
import os
import sys
from pathlib import Path

from scripts.damage_build import ROOT
from scripts.death_build import run as parent
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import revision, successor
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = ROOT / "evals/semantic_lifting/srd_effects/applicability"
RELEASE = "fa9db71575732900a05db1f1ea673e733e76eefa2b40b00d676aedd142d47756"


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
        "protocol": om / "Research/preflight/applicability.md",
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
        "amount": re / "src/damage/allocation.in",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    cases = {}

    def construct():
        from scripts.applicability_cases import snapshots
        from semantic_lifting.applicability import compile_selectors

        parent(archive, fixtures, out)

        def read(name):
            return json.loads((out / (name + ".json")).read_bytes())

        artifacts = [
            read(k)
            for k in ("subscriptions", "allocation", "spell_acid_splash", "life")
        ]
        require(
            [artifacts[-1]["canonical_sha256"]]
            == json.loads(paths["life_pin"].read_bytes()),
            "life pin",
        )
        raw = archive.read_bytes()
        for key in ("damage", "mitigation", "concentration", "death"):
            raw = successor(raw, json.loads((q / f"srd-{key}.json").read_bytes()))
        require(digest(raw) == RELEASE, "revision 9")
        patch = json.loads((q / "srd-applicability.json").read_bytes())
        raw = successor(raw, patch)
        require(
            digest(raw)
            == "7afd9bc07b3eb53e9461da7b07096f912cf6ce3ad31078eccad98c0049b8169d",
            "revision 10",
        )
        g, m = project(raw, descriptor(raw))
        rev = digest(
            revision().encode()
            + (root / "semantic_lifting/applicability.py").read_bytes()
        )

        def compile_graph(graph):
            return compile_selectors(graph, m, *artifacts, rev)

        art = compile_graph(g)
        negative = 0
        for edge in patch["edges"] + [
            {"predicate": "exception_to", "object": artifacts[0]["rule_id"]}
        ]:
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
            == "790417d4a8b48918c388580c2b6fc9843d4065845c0c8a2c808030b2f7ee3eb0",
            "snapshot drift",
        )
        require(
            len(cases) == 17
            and all(v["actors"] and v["record"] for v in cases.values()),
            "snapshots",
        )
        (out / "selectors.json").write_bytes(canonical(art))
        routes = art["decision"]["routes"][0]["steps"][0]["selectors"]
        require(
            {s["source"] for s in routes} == {"feature", "effect", "entry"},
            "source kinds",
        )
        print("release", digest(raw), "policy", art["canonical_sha256"])
        return {
            "artifacts": len(artifacts),
            "vectors": len(cases),
            "snapshots": len(cases),
            "predicates": sum(len(s["tests"]) for s in routes),
            "negative": negative,
            "evidence": len(art["evidence"]["units"]),
        }

    with gate.experiment(
        "srd-applicability",
        DATA / "plan.json",
        archive,
        {"inputs": "reviewed", "consumer": "applicability"},
        frozen,
        check=out is None,
        construct=construct if out else None,
    ) as receipt:
        if score:
            from scripts.applicability_replay import replay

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
