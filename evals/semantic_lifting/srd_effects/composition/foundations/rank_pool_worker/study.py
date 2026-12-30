"""Compare the Buddy worker against the frozen, independent capacity vectors."""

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
evidence = here.parent / "rank_pools/summary.json"


def freeze():
    parent = "c66d5bab9bc907c9d42b1066921a3dd01bedbe73"
    engine = os.environ["E"]
    host = os.environ["PHOST"]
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
        gold=gate.digest(os.environ["POOLG"]),
        index=gate.digest(os.environ["PINDEX"]),
        program=gate.digest(os.environ["POOLPROGRAM"]),
        prior_program=gate.digest(os.environ["ENTRYPROGRAM"]),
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
            out.parent / "pool-engine",
            Path(os.environ["PHOST"]),
            os.environ["POOLPROGRAM"],
            here / "host.py",
            frozen,
        )
        prior = gate.load(here.parent / "rank_entry_worker/summary.json")
        old = result["prior"]
        require(
            old["trace"] == prior["trace"]
            and old["coordinates"]["trace"] == prior["coordinates"]
            and old["stats"] == prior["stats"],
            "prior regression",
        )
        require(
            result["trace"] == source["trace"]
            and all(
                v == source["stats"][k]
                for k, v in result["stats"].items()
                if k != "invalid"
            ),
            "capacity mismatch",
        )
        stats = dict(
            result["stats"],
            parity=old["stats"]["parity"],
            decisions=old["stats"]["decisions"],
            replay=1,
            refused=2,
        )
        require(freeze() == frozen, "release drift")
        report = dict(
            stats=stats,
            trace=result["trace"],
            entry=prior["trace"],
            coordinates=prior["coordinates"],
            program=frozen["program"],
            readers={
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in ["capacity.rs", "progression.rs"]
            },
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-pool-worker",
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
