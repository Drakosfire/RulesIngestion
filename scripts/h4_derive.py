"""Admission and construction. Scoring never runs before graph compilation."""

import argparse
import os
import sys
from pathlib import Path

from semantic_lifting.decision_graph import project
from semantic_lifting.derive import derive
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--action", required=True)
    p.add_argument("--variants", action="store_true")
    p.add_argument("--score", action="store_true")
    args = p.parse_args()
    om = Path(os.environ["OM"])
    re = Path(os.environ["RE"]) / "src"
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    plan = ROOT / "evals/semantic_lifting/srd_effects/h4-derivation.json"
    raw = args.archive.read_bytes()
    files = {
        "protocol": om / "Research/preflight/h4-derivation.md",
        "reader": ROOT / "semantic_lifting/reviewed.py",
        "evaluator": re / "lib.rs",
        "operators": re / "operations.rs",
        "adapter": re / "main.rs",
    }
    frozen = dict(
        reference=digest(raw), **{k: gate.digest(v) for k, v in files.items()}
    )
    delta = gate.load(om / "Docs/Plans/RulesGraph/srd-grant-relations.json")
    require(delta["parent"].startswith("de2ab44"), "parent")
    active = {"reference": delta["parent"][:7], "construction": "derived"}
    compiler = digest(
        b"".join(
            (ROOT / "semantic_lifting" / f).read_bytes()
            for f in ("decision_graph.py", "derive.py", "srd_program.py", "reviewed.py")
        )
    )
    state = {}

    def construct():
        g, meta = project(raw, delta)
        print(meta["members"], len(g.nodes), len(g.edges), len(meta["secondary_pages"]))
        baseline = derive(g, meta, "sleep", compiler)
        routes = baseline["decision"]["routes"]
        require(
            len(routes) == 2 and all(not r["hold"] for r in routes),
            str([r["hold"] for r in routes]),
        )
        broken = Slice(
            g.nodes,
            [e for e in g.edges if e["predicate"] != "default_threshold"],
            g.evidence,
        )
        failures = derive(broken, meta, "sleep", compiler)["decision"]["routes"]
        require(
            all(
                r["hold"] and "default_threshold" in r["hold"] and not r["steps"]
                for r in failures
            ),
            "provider removal",
        )
        state.update(graph=g, meta=meta)
        return {
            "citations": len(baseline["evidence"]["units"]),
            "routes": len(routes),
            "operations": sum(len(r["steps"]) for r in routes),
            "missing_provider": len(failures),
        }

    with gate.experiment(
        "srd-h4-derivation",
        plan,
        args.archive,
        active,
        frozen,
        check=args.check,
        construct=construct,
    ) as receipt:
        if args.check:
            return
        print(receipt.stem, compiler)
        artifact = derive(state["graph"], state["meta"], args.action, compiler)
        args.out.mkdir()
        (args.out / "artifact.json").write_bytes(canonical(artifact))
        print(
            artifact["canonical_sha256"],
            [
                (r["id"], r["hold"], len(r["steps"]))
                for r in artifact["decision"]["routes"]
            ],
        )

        controls = {}
        if args.variants:
            require(args.action == "sleep", "baseline controls")
            from scripts.h4_variants import variants

            for name, variation in variants(
                state["graph"], state["meta"], compiler, artifact
            ):
                (args.out / (name + ".json")).write_bytes(canonical(variation))
                controls[name] = variation
        if args.score:
            from scripts.h4_score import score

            require(args.variants == (args.action == "sleep"), "run complete controls")
            target = Path(os.environ["CARGO_TARGET_DIR"])
            score(
                raw,
                state["graph"],
                args.out,
                target / "release/rulesengine",
                target / "debug/rulesengine",
                artifact,
                controls,
            )


if __name__ == "__main__":
    main()
