"""Compare pool relationships against independently read source tables."""

import os
from pathlib import Path

import gate
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.physical import (
    files,
)

here = Path(__file__).resolve().parent
baseline = here.parent / "rank_entry_worker/summary.json"


def freeze():
    return {
        label: gate.digest(path) for p in (25, 26) for label, path in files(p).items()
    } | {
        k: gate.digest(os.environ[v])
        for k, v in zip(
            ["gold", "index", "book", "program"],
            ["ENTRYG", "PINDEX", "SRD", "ENTRYPROGRAM"],
            strict=True,
        )
    }


def experiment(check, construct=None):
    return gate.experiment(
        "h4-rank-pools",
        here / "plan.json",
        baseline,
        dict(pools="compiled"),
        freeze(),
        construct=construct,
        check=check,
    )
