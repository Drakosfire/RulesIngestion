"""Control for refusal caused by a novel role name in the full cloud trial."""

import os
import sys
from pathlib import Path
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import require, canonical, digest
from .graph import HERE, CLOUDS
from . import study

gate = study.gate
FAMILY = "h4-held259-motion"
BASE = Path(os.environ["U"]) / "trial17"
METRICS = ["roots", "decisions", "records", "opaque"]


def pins():
    frozen = study.pins()
    require(frozen == gate.load(HERE / "plan.json")["freeze"], "prior drift")
    require(gate.digest(BASE) == gate.digest(BASE.with_name("trial71")), "unpaired")
    return dict(frozen, motion=gate.digest(HERE / "motion.py"), trial=gate.digest(BASE))


def settings(frozen):
    return dict(graph=digest(canonical([study.settings(frozen), frozen["motion"]])))


def run(out, frozen):
    gold = study.BASE.with_suffix(".gold")
    src = gate.load(gold)["graph"]["sources"]
    before = gate.load(BASE)["arms"]["whole"]
    g, u = read_gold(gold.read_bytes(), frozen["area_gold"])
    keys = study.intervention(
        g, u, set(gate.load(study.HISTORY)["facts"]), "whole", gate.load(study.BINDINGS)
    )
    require(
        digest(
            project_gold(
                g,
                u,
                release=src["release"],
                overlays=src["overlays"]
                + [digest(canonical([study.settings(frozen), "whole", sorted(keys)]))],
            )
        )
        == before["graph"],
        "parent graph",
    )
    for k in CLOUDS:
        node = g.nodes[k + "_movement"]
        s = node["semantics"]
        require(
            s
            == dict(
                audience="recipient",
                occurrence="movement",
                area_fields=sorted(node["mechanics"]),
            ),
            "role",
        )
        node["semantics"] = dict(recipient="area", area_fields=s["area_fields"])
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"]
        + [digest(canonical([settings(frozen), before["graph"]]))],
    )
    graph, text = read_gold(raw, digest(raw))
    require(text == u and graph.evidence == g.evidence, "evidence")
    stops, rows, ids, _ = study.compare(
        graph, text, gate.load(study.BASE.with_suffix(".compiled")), keys, set()
    )
    require(
        all(stops[k] == before["stops"][k] for k in keys - CLOUDS.keys()),
        "unrelated stop",
    )
    require(pins() == frozen, "drift")
    study.prior.old.write(
        out, canonical(dict(graph=digest(raw), stops={k: stops[k] for k in CLOUDS}))
    )
    return dict(
        roots=len(ids), opaque=len(ids), records=len(rows), decisions=len(stops)
    )


if __name__ == "__main__":
    frozen = pins()
    with gate.experiment(
        FAMILY,
        HERE / "motion-plan.json",
        BASE,
        settings(frozen),
        frozen,
        check=len(sys.argv) == 1,
        construct=lambda: run(Path(sys.argv[1]), frozen),
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.digest(sys.argv[1]),
                gate.load(receipt)["measurements"],
            )
