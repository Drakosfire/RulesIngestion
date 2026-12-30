"""Compare the Buddy worker against the frozen, independent change windows."""

import os
import sys
import subprocess
from hashlib import sha256
from pathlib import Path

import gate
from semantic_lifting.reviewed import canonical, require
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry_worker.study import (
    worker_replay,
)


here = Path(__file__).resolve().parent
evidence = here.parent / "rank_changes/summary.json"


def freeze():
    parent = "2c6f050fa79b86e857b6e78f9b99c3f089931a2b"
    engine = os.environ["E"]
    host = os.environ["CHHOST"]
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", parent, "HEAD"], cwd=engine, check=True
    )

    def pin(root, rev):
        require(
            not subprocess.check_output(
                ["git", "status", "--porcelain", "--untracked-files=no"], cwd=root
            ),
            "dirty release",
        )
        return sha256(
            subprocess.check_output(["git", "rev-parse", rev], cwd=root)
        ).hexdigest()

    return dict(
        engine_base=pin(engine, parent),
        host=pin(host, "HEAD"),
        gold=gate.digest(os.environ["CHG"]),
        windows=gate.digest(os.environ["CHWINDOWS"]),
        rollback=gate.digest(os.environ["POOLPROGRAM"]),
        program=gate.digest(os.environ["CPROGRAM"]),
        prior_program=gate.digest(os.environ["SPROGRAM"]),
        entry=gate.digest(os.environ["ENTRYPROGRAM"]),
    )


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        source = gate.load(evidence)
        require(
            (source["revision"], source["program"])
            == (frozen["gold"], frozen["program"]),
            "program drift",
        )
        engine = Path(os.environ["E"])
        result = worker_replay(
            out,
            engine,
            out.parent / "change-engine",
            Path(os.environ["CHHOST"]),
            os.environ["CPROGRAM"],
            here / "host.py",
            frozen,
        )
        prior = gate.load(here.parent / "rank_selection_worker/summary.json")
        old = result["prior"]
        require(
            old["trace"] == prior["trace"]
            and old["prior"]["trace"] == prior["capacity"]
            and old["prior"]["prior"]["trace"] == prior["entry"]
            and old["prior"]["prior"]["coordinates"]["trace"] == prior["coordinates"]
            and all(
                old["stats"][k] == v for k, v in prior["stats"].items() if k != "parity"
            ),
            "prior regression",
        )
        stats = dict(result["stats"], parity=old["stats"]["tiers"])
        require(
            stats["refresh"] == source["stats"]["rests"]
            and stats["advance"] == source["stats"]["advances"]
            and stats["initial"] == stats["sources"] == source["stats"]["sources"]
            and stats["covered"]
            == prior["stats"]["collection"] + prior["stats"]["ordinary"]
            and stats["over"] > 0
            and stats["allowed"] > 0
            and frozen["windows"] == source["trace"],
            "change scope",
        )
        require(freeze() == frozen, "release drift")
        report = dict(
            stats=stats,
            trace=result["trace"],
            entry=prior["entry"],
            choices=prior["trace"],
            capacity=prior["capacity"],
            coordinates=prior["coordinates"],
            program=frozen["program"],
            readers={
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in [
                    "capacity.rs",
                    "progression.rs",
                    "selection.rs",
                    "revisions.rs",
                ]
            },
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-change-worker",
        here / "plan.json",
        evidence,
        dict(consumer="worker"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
