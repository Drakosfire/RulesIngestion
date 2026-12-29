"""Compile once inside preflight. Preserve evidence separately from consumer data."""

import json
import os
from pathlib import Path
import sys

import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.ordinary import attach, compile_actions
from semantic_lifting.reviewed import canonical, digest, require

HERE = Path(__file__).parent
PRIOR = HERE.parent / "activated/projection"
ITEM = Path(os.environ["IT"]) / "transfer17"
BUNDLE = Path(os.environ["BU"]) / "apps/live_control_server/services/attack_bundle"


def construct(output, paths):
    raw = paths["gold"].read_bytes()
    g, u = read_gold(raw, gate.load(ITEM)["graph"])
    spec = gate.load(HERE / "relationships.json")
    attach(g, spec)
    src = json.loads(raw)["graph"]["sources"]
    extended = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [gate.digest(HERE / "relationships.json")],
    )
    g, _ = read_gold(extended, digest(extended))
    prior = gate.load(PRIOR / "transfer-receipt.json")
    require(
        gate.digest(PRIOR / "transfer-sources.json") == prior["sources"],
        "grant witnesses",
    )
    program = compile_actions(
        g,
        spec["menu"],
        gate.load(paths["economy"]),
        gate.load(paths["grants"])["grants"],
        gate.load(PRIOR / "transfer-sources.json"),
    )
    port = program["ports"]["standard"]
    require(
        len(port["roots"]) == 12 and len(port["alternatives"]) == 3,
        "partial construction",
    )
    output.write_bytes(canonical(program))
    output.with_suffix(".proof").write_bytes(
        canonical(dict(graph=digest(extended), program=gate.digest(output)))
    )
    return dict(
        roots=len(port["roots"]),
        grants=len(port["alternatives"]),
        witnesses=sum(
            len(e["providers"])
            for e in g.edges
            if e.get("role") == "form" and e["subject"] == spec["menu"]
        ),
    )


if __name__ == "__main__":
    paths = dict(
        gold=ITEM.with_suffix(".gold"),
        equipment=BUNDLE / "items.json",
        economy=BUNDLE / "economy.json",
        grants=PRIOR / "transfer-programs.json",
    )
    with gate.experiment(
        "h4-standard-actions",
        HERE / "plan.json",
        PRIOR / "transfer-receipt.json",
        dict(actions="universal"),
        {k: gate.digest(v) for k, v in paths.items()},
        construct=lambda: construct(Path(sys.argv[1]), paths),
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])
