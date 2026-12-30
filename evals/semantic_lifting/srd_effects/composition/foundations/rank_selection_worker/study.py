"""Compare the Buddy worker against the frozen, independent selection vectors."""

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
evidence = here.parent / "rank_selections/summary.json"


def freeze():
    parent = "f0befc4bbbf83fbc04bd04b4dccf8440d5f0817f"
    engine = os.environ["E"]
    host = os.environ["SHOST"]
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
        gold=gate.digest(os.environ["SGOLD"]),
        index=gate.digest(os.environ["SINDEX"]),
        program=gate.digest(os.environ["SPROGRAM"]),
        prior_program=gate.digest(os.environ["POOLPROGRAM"]),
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
            out.parent / "selection-engine",
            Path(os.environ["SHOST"]),
            os.environ["SPROGRAM"],
            here / "host.py",
            frozen,
        )
        prior = gate.load(here.parent / "rank_pool_worker/summary.json")
        old = result["prior"]
        require(
            old["trace"] == prior["trace"]
            and old["prior"]["trace"] == prior["entry"]
            and old["prior"]["coordinates"]["trace"] == prior["coordinates"]
            and all(prior["stats"][k] == v for k, v in old["stats"].items()),
            "prior regression",
        )
        require(
            result["trace"] == source["trace"]
            and all(
                v == source["stats"][k]
                for k, v in result["stats"].items()
                if k not in {"invalid", "mixed", "replay", "refused"}
            ),
            "choice mismatch",
        )
        stats = dict(result["stats"], parity=prior["stats"]["parity"])
        require(freeze() == frozen, "release drift")
        report = dict(
            stats=stats,
            trace=result["trace"],
            entry=prior["entry"],
            capacity=prior["trace"],
            coordinates=prior["coordinates"],
            program=frozen["program"],
            readers={
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in ["capacity.rs", "progression.rs", "selection.rs"]
            },
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-selection-worker",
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
