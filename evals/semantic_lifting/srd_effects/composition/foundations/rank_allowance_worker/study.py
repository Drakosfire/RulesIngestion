"""Replay account limits through the existing worker and historical host."""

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
evidence = here.parent / "rank_allowances/summary.json"


def freeze():
    from evals.semantic_lifting.srd_effects.composition.foundations.rank_training_worker.study import (
        freeze as baseline,
    )

    engine = os.environ["E"]
    parent = "2d99a3b4f6f2a705b2a8ff09ac66c9996cb95d6e"
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", parent, "HEAD"], cwd=engine, check=True
    )
    return dict(
        baseline(),
        engine_parent=sha256(
            subprocess.check_output(["git", "rev-parse", parent], cwd=engine)
        ).hexdigest(),
        resource_index=gate.digest(os.environ["RCI"]),
        allowances=gate.digest(os.environ["RCPROGRAM"]),
        funding=gate.digest(os.environ["RCF"]),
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
        require(source["program"] == frozen["allowances"], "program drift")
        engine = Path(os.environ["E"])
        owners, expected = previous.domains(frozen)
        (out / "tracks.json").write_bytes(canonical(owners))
        for name, provider in [("inputs", growth), ("saves", oracle)]:
            values = provider.printed(os.environ["SRD"])
            (out / (name + ".json")).write_bytes(
                canonical([[k, r, q] for k, r, q, _ in provider.cases(values)])
            )
        from evals.semantic_lifting.srd_effects.composition.foundations.rank_allowances import (
            oracle as limits,
        )

        (out / "ranks.json").write_bytes(
            canonical(
                [[k, r] for k, r, _ in limits.cases(limits.printed(os.environ["SRD"]))]
            )
        )
        result = worker_replay(
            out,
            engine,
            out.parent / "observation-engine",
            Path(os.environ["HPHOST"]),
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(frozen, prior_program=frozen["branches"]),
        )
        old = result["prior"]
        previous_save = gate.load(here.parent / "rank_training_worker/summary.json")
        require(
            old["trace"] == previous_save["trace"]
            and old["details"] == previous_save["details"]
            and dict(old["stats"], prior=25080) == previous_save["stats"],
            "training drift",
        )
        old = old["prior"]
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
                for k in ("single", "paired", "absent", "overlaps")
            ),
            "limit mismatch",
        )
        require(
            stats["rejected"] == 10 and stats["repeat"] == 1,
            "boundaries",
        )
        require(freeze() == frozen, "release changed")
        report = dict(
            stats=stats,
            program=frozen["allowances"],
            trace=result["trace"],
            previous=previous_save["trace"],
            readers={
                n: gate.digest(engine / "src/bin/attacks" / n)
                for n in [*previous_save["readers"], "allowances.rs"]
            },
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-allowance-worker",
        here / "plan.json",
        evidence,
        dict(allowances="worker"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
