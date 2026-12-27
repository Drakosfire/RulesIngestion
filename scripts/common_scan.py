"""Inventory overlapping authority before lowering to executable terms."""

import json
from scripts.common_gold import cohort
from semantic_lifting.common_terms import providers
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require, canonical

REVISION = "2a53acc8fc726cbe9ae3b70019464b90581a302f7b1f27f4665d79d0984b921a"


def reference(bundle):
    return {
        r["id"]: r
        for name in ("attacks", "factory")
        for r in json.loads((bundle / (name + ".json")).read_bytes())["decision"][
            "routes"
        ]
    }


def terms(route):
    (step,) = route["steps"]
    return {k: v for k, v in step.items() if k != "program"}


def qualify(paths, out):
    g, units = read_gold(paths["revision"].read_bytes(), REVISION)
    runtime, linked, composed, holds = providers(g, units)
    original = cohort(paths["catalog"], paths["prior"], paths["bundle"])
    live = reference(paths["bundle"])
    require(sorted(holds) == original["ids"], "root drift")

    def diff(old, new):
        return dict(
            lost=sorted(old.keys() - new.keys()),
            extra=sorted(new.keys() - old.keys()),
            changed=sorted(
                k
                for k in old.keys() & new.keys()
                if canonical(old[k]) != canonical(new[k])
            ),
        )

    delta = dict(
        runtime=diff(
            {k: terms(v) for k, v in live.items()},
            {k: terms(v) for k, v in runtime.items()},
        ),
        linked=diff(
            original["previous"],
            {k: r["sha256"] for k, r in linked.items() if not r["program"]["held"]},
        ),
    )
    print(delta, sorted(composed), flush=True)
    return dict(
        runtime=runtime, linked=linked, composed=composed, holds=holds, delta=delta
    ), dict(
        roots=len(holds),
        baseline=len(original["previous"]),
        runtime=len(runtime),
        linked=len(linked),
        composed=len(composed),
    )
