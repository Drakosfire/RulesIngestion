"""Replay save sources through the existing worker and historical host."""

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
evidence = here.parent / "rank_training/summary.json"


def freeze():
    parent = "4bdbd09f40f5dce6250d17eec417aaad2f65828f"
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
        training=gate.digest(os.environ["SVPROGRAM"]),
        index=gate.digest(os.environ["SVI"]),
        catalog=gate.digest(os.environ["OINDEX"]),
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
        from evals.semantic_lifting.srd_effects.composition.foundations.rank_observations import (
            study as previous,
        )
        from evals.semantic_lifting.srd_effects.composition.foundations.rank_growth import (
            oracle as growth,
        )
        from evals.semantic_lifting.srd_effects.composition.foundations.rank_training import (
            oracle,
        )

        source = gate.load(evidence)
        require(source["program"] == frozen["training"], "program drift")
        engine = Path(os.environ["E"])
        owners, expected = previous.domains(frozen)
        (out / "tracks.json").write_bytes(canonical(owners))
        for name, provider in [("inputs", growth), ("saves", oracle)]:
            values = provider.printed(os.environ["SRD"])
            (out / (name + ".json")).write_bytes(
                canonical([[k, r, q] for k, r, q, _ in provider.cases(values)])
            )
        result = worker_replay(
            out,
            engine,
            out.parent / "observation-engine",
            Path(os.environ["HPHOST"]),
            os.environ["SVPROGRAM"],
            here / "host.py",
            dict(frozen, prior_program=frozen["branches"]),
        )
        old = result["prior"]
        reference = gate.load(here.parent / "rank_observations/summary.json")
        require(
            old["trace"] == expected == reference["trace"]
            and dict(old["stats"], prior=25080) == reference["stats"],
            "menu drift",
        )
        older = gate.load(here.parent / "rank_growth_worker/summary.json")
        old = old["prior"]
        require(
            old["trace"] == older["trace"] == reference["growth"]
            and dict(old["stats"], parity=old["prior"]["stats"]["pairs"])
            == older["stats"],
            "growth drift",
        )
        for key in ("branches", "changes", "choices", "capacity", "entry"):
            old = old["prior"]
            require(old["trace"] == older[key], "prior " + key)
        require(old["coordinates"]["trace"] == older["coordinates"], "coordinate drift")
        stats = dict(result["stats"], prior=reference["stats"]["paired"])
        require(
            result["trace"] == source["trace"]
            and all(
                stats[k] == source["stats"][k]
                for k in ("single", "paired", "scores", "overlaps")
            ),
            "training mismatch",
        )
        require(
            stats["holds"] == 2 and stats["rejected"] == 9 and stats["repeat"] == 1,
            "boundaries",
        )
        require(freeze() == frozen, "release changed")
        report = dict(
            stats=stats,
            program=frozen["training"],
            trace=result["trace"],
            details=result["details"],
            previous=expected,
            readers={
                n: gate.digest(engine / "src/bin/attacks" / n)
                for n in [*reference["readers"], "training.rs"]
            },
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-training-worker",
        here / "plan.json",
        evidence,
        dict(training="worker"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
