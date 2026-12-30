"""Register source, physical locators and printed controls for the branch study."""

import os
from pathlib import Path
import gate
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.physical import (
    files,
)

here = Path(__file__).resolve().parent
PAGES = (41, 42, 46, 50, 51, 61, 62)


def freeze():
    return (
        {k: gate.digest(p) for page in PAGES for k, p in files(page).items()}
        | {
            k: gate.digest(os.environ[v])
            for k, v in dict(
                gold="CHG", program="CPROGRAM", book="SRD", index="BINDEX"
            ).items()
        }
        | dict(features=gate.digest(here.parent / "class_features/summary.json"))
    )


def experiment(frozen, construct, check=False):
    return gate.experiment(
        "h4-rank-branches",
        here / "plan.json",
        here.parent / "rank_change_worker/summary.json",
        dict(branches="local"),
        frozen,
        construct=construct,
        check=check,
    )
