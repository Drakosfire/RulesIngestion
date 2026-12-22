"""H4 offline entry point. Keep the release and derived traces private."""

import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from zipfile import ZipFile
from semantic_lifting.reviewed import build, canonical, digest, load_graph, require

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "evals/semantic_lifting/srd_effects/h4.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--engine", type=Path)
    parser.add_argument("--controls", type=Path)
    args = parser.parse_args()
    if args.controls and not args.engine:
        parser.error("need --engine")
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    files = {
        "reference": args.archive,
        "profile": om / "Research/preflight/h4.json",
        "protocol": om / "Research/preflight/h4.md",
        "mira": ROOT / "scripts/sl10.py",
        "sleep": ROOT / "scripts/run_srd_effects.py",
        "reader": ROOT / "semantic_lifting/srd_program.py",
        "effects": ROOT / "semantic_lifting/effect_program.py",
    }
    raw = {k: p.read_bytes() for k, p in files.items()}
    frozen = {k: digest(v) for k, v in raw.items()}
    state = {}

    def construct():
        profile = json.loads(raw["profile"])
        require(frozen["reference"] == profile["release"], "archive pin")
        with ZipFile(BytesIO(raw["reference"])) as archive:
            graph, pdf = load_graph(archive, profile)
        artifact = build(graph, profile, frozen["profile"], pdf)
        state.update(artifact=artifact, graph=graph, profile=profile)
        routes = artifact["decision"]["routes"]
        require(
            all(r["hold"] is None for r in routes), str([r["hold"] for r in routes])
        )
        return dict(
            routes=len(routes),
            citations=len(artifact["evidence"]["units"]),
            operations=sum(len(r["steps"]) for r in routes),
        )

    active = dict(graph="de2ab44", decision="compiled")
    with gate.experiment(
        "srd-h4",
        PLAN,
        args.archive,
        active,
        frozen,
        check=args.check,
        construct=construct,
    ) as receipt:
        if args.check:
            return
        print(receipt.stem)
        artifact = state["artifact"]
        print(artifact["canonical_sha256"], len(artifact["evidence"]["units"]))
        args.output.mkdir()
        (args.output / "artifact.json").write_bytes(canonical(artifact))
        if args.engine:
            from scripts.h4_replay import controls, replay

            with ZipFile(BytesIO(raw["reference"])) as archive:
                replay(state, archive, args.output, args.engine, args.controls)
            for name, v in controls(state):
                print(name, v["canonical_sha256"])


if __name__ == "__main__":
    main()
