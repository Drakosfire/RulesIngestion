"""Compare the Buddy worker against the printed growth cases."""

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
evidence = here.parent / "rank_growth/summary.json"


def freeze():
    parent = "19a3305651da637c6de3b9dca95ff41fbba32deb"
    engine = os.environ["E"]
    host = os.environ["HPHOST"]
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
        gold=gate.digest(os.environ["HPG"]),
        branches=gate.digest(os.environ["BRPROGRAM"]),
        book=gate.digest(os.environ["SRD"]),
        changes=gate.digest(os.environ["CPROGRAM"]),
        windows=gate.digest(os.environ["CHWINDOWS"]),
        rollback=gate.digest(os.environ["POOLPROGRAM"]),
        program=gate.digest(os.environ["HPPROGRAM"]),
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
        from evals.semantic_lifting.srd_effects.composition.foundations.rank_growth import (
            oracle,
        )

        values = oracle.printed(os.environ["SRD"])
        (out / "inputs.json").write_bytes(
            canonical([[k, r, q] for k, r, q, _ in oracle.cases(values)])
        )
        result = worker_replay(
            out,
            engine,
            out.parent / "growth-engine",
            Path(os.environ["HPHOST"]),
            os.environ["HPPROGRAM"],
            here / "host.py",
            dict(frozen, prior_program=frozen["branches"]),
        )
        prior = gate.load(here.parent / "rank_branch_worker/summary.json")
        old = result["prior"]
        via = old["prior"]["prior"]
        require(
            old["trace"] == prior["trace"]
            and old["prior"]["trace"] == prior["changes"]
            and via["trace"] == prior["choices"]
            and via["prior"]["trace"] == prior["capacity"]
            and via["prior"]["prior"]["trace"] == prior["entry"]
            and via["prior"]["prior"]["coordinates"]["trace"] == prior["coordinates"]
            and dict(old["stats"], parity=old["prior"]["stats"]["covered"])
            == prior["stats"],
            "prior regression",
        )
        stats = dict(result["stats"], parity=old["stats"]["pairs"])
        require(
            source["trace"] == result["trace"]
            and all(
                stats[k] == source["stats"][k]
                for k in ("single", "paired", "scores", "rolls", "holds")
            )
            and stats["rejected"] == 15
            and stats["unknown"] == 3
            and stats["mixed"] == 5
            and stats["rollback"] == stats["replay"] == 1,
            "growth drift",
        )
        require(freeze() == frozen, "release drift")
        report = dict(
            stats=stats,
            trace=result["trace"],
            entry=prior["entry"],
            choices=prior["choices"],
            changes=prior["changes"],
            branches=prior["trace"],
            capacity=prior["capacity"],
            coordinates=prior["coordinates"],
            program=frozen["program"],
            readers={
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in [
                    "growth.rs",
                    "branches.rs",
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
        "h4-rank-growth-worker",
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
