"""Reproduce the blocked zero-gain result under a distinct, no-promotion contract."""

import sys
from pathlib import Path

from . import study as s

STAGE = "synthesis"
BASE = s.HERE / "synthesis-plan.json"
PLAN = s.HERE / "verification-plan.json"
NAME = "h4-agency-turn-verification"
BLOCKED = "e7951e16500f0a3bed5c67df12494704eaeb8f16a54fbb1a6910db19949fda6b"


def frozen():
    return dict(
        s.pins(STAGE),
        verification=s.gate.digest(__file__),
        original=s.gate.digest(BASE),
    )


def measure(report, parent):
    s.require(
        report["new"] == [] and report["held"].keys() == parent["held"].keys(),
        "unexpected gain or loss",
    )
    s.require(report["attempted"] == len(parent["held"]), "incomplete coverage")
    s.require(report["qualified"] == parent["qualified"], "behavior drift")
    cross = report["cross"]
    for key, proof in cross.items():
        s.require(
            proof["program"] == parent["qualified"][key]["program"], "different program"
        )
        s.require(
            proof["accepted"]
            and proof["refused"]
            and proof["relabeled"] == proof["accepted"] + proof["refused"],
            "incomplete cross proof",
        )
    return dict(
        cross=len(cross),
        cross_accepted=sum(v["accepted"] for v in cross.values()),
        cross_refused=sum(v["refused"] for v in cross.values()),
        cross_opaque=sum(v["relabeled"] for v in cross.values()),
    )


def main():
    f = frozen()
    baseline = s.parent(STAGE)
    with_probe = len(sys.argv) == 2

    def construct():
        out = Path(sys.argv[1])
        counts = s.run(STAGE, out)
        s.require(f == frozen(), "changed inputs")
        s.require(s.gate.digest(out) == BLOCKED, "failed to reproduce blocked report")
        return counts | measure(s.gate.load(out), s.gate.load(baseline))

    with s.gate.experiment(
        NAME,
        PLAN,
        baseline,
        s.settings(STAGE, s.pins(STAGE)),
        f,
        check=not with_probe,
        construct=construct,
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                s.gate.digest(sys.argv[1]),
                s.gate.load(receipt)["measurements"],
            )


if __name__ == "__main__":
    main()
