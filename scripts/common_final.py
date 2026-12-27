"""Rebuild from the archive and compare after retiring the historical entry points."""

import json

from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, require, digest
from scripts import common_compile, common_gold, common_parity
from scripts.common_refusals import adversarial
from scripts.common_scan import REVISION


def qualify(paths, out):
    raw = common_gold.build(paths["archive"], paths["folder"], paths["pages"])
    require(
        digest(raw) == REVISION and paths["revision"].read_bytes() == raw,
        "graph rebuild",
    )
    compiled, metrics = common_compile.qualify(paths, out)
    # Never use cached programs as a substitute for construction.
    with out.with_suffix(".compiled").open("xb") as f:
        f.write(canonical(compiled))
    require(
        canonical(compiled["rows"])
        == canonical(json.loads(paths["programs"].read_bytes())["rows"]),
        "program rebuild",
    )
    g, units = read_gold(raw, REVISION)
    controls = adversarial(g, units, paths["folder"], compiled["rows"])
    result, counts = common_parity.qualify(
        dict(paths, programs=out.with_suffix(".compiled")), out
    )
    require(
        digest(canonical(result))
        == "e20b5c4e824a67b6f0a508e888439db9cb06a04a880e61c5cebe833b48bf4698",
        "receipt drift after retirement",
    )
    return dict(
        graph=REVISION,
        programs=digest(canonical(compiled)),
        controls=controls,
        parity=result,
    ), {**controls, **counts, "roots": metrics["roots"], "opaque": metrics["renamed"]}
