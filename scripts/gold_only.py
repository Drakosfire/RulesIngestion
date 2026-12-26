"""Offline-only diagnostics. Never route an action using these labels."""

from scripts import roll_grants as prior
from semantic_lifting import (
    restoration,
    temporary,
    save_condition,
    touch_action,
    sense_grants,
    roll_grants,
)
from semantic_lifting.reviewed import Review, require, canonical, digest
from scripts.lifecycle_build import successor
from scripts.projection_probe import indexed
from mechanical_definitions.touch_export import joined
from scripts.roll_grants import history, previous, history_sight
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import os


def portfolio(paths, reference):
    p = history.portfolio
    raw = paths["archive"].read_bytes()
    root = paths["patch"].parent
    for name in p.PATCHES:
        raw = successor(raw, json.loads((root / f"srd-{name}.json").read_bytes()))
    raw = history.prior.successor(
        raw, json.loads((root / "srd-poison-spray.json").read_bytes())
    )
    for name in ["ignition", *history.CHAIN, "patch", "sense_patch", "roll_patch"]:
        raw = successor(raw, json.loads(paths[name].read_bytes()))
    require(digest(raw) == reference["graph"], "wrong graph")
    graph, meta = p.project(raw, p.descriptor(raw))
    graph = history.prior.bind(
        graph, meta, json.loads(paths["bindings"].read_bytes()), Path(os.environ["M32"])
    )
    return graph, meta


def diagnose(paths, stage, out):
    result = stage.parent / "control"
    metrics = prior.compare(paths, stage, result)
    require(result.read_bytes() == paths["reference"].read_bytes(), "baseline drift")
    reference = json.loads(result.read_bytes())
    graph, meta = portfolio(paths, reference)
    g = indexed(graph)
    units = joined(paths["archive"])
    members = touch_action.wizard_members(g)
    found = history.portfolio.discover(graph, meta)
    records = {}
    for k in reference["held"]:
        routes, holds = found[k]
        require(not routes, "unexpected construction")
        row = dict(holds)
        for label, fn, args in [
            ("heal", restoration.lower, ()),
            ("cleanse", restoration.remove_conditions, ()),
            ("temporary", temporary.lower, ()),
            ("condition", save_condition.lower, ()),
            ("speed", touch_action.lower, (units, members)),
            ("sense", sense_grants.lower, (units,)),
            ("roll", roll_grants.lower, (units,)),
        ]:
            try:
                fn(g, k, *args)
            except Review as error:
                row[label] = str(error)
            else:
                row[label] = "direct only - inspect discovery"
        records[k] = row
    require(len(records) == 296, "held set")
    extra = {}
    if "owned" in paths:
        require(
            canonical(records) == paths["diagnostic"].read_bytes(), "diagnostic drift"
        )
        extra = paired(
            graph,
            meta,
            units,
            reference,
            records,
            json.loads(paths["owned"].read_bytes()),
        )
    out.write_bytes(canonical(records))
    return dict(
        metrics,
        diagnosed=len(records),
        **extra,
        unchanged=sum(bool(v) for v in reference["retained"].values())
        + len(reference["routes"]),
    )


def paired(graph, meta, units, reference, records, edges):
    from scripts.projection_probe import Slice, probe

    key = "spell_poison_spray"

    def change(rows):
        return Slice(graph.nodes, rows, graph.evidence)

    minus = [
        e
        for e in graph.edges
        if not (e["subject"] == key and e.get("role") == "attack_effect")
    ]
    require(
        len(minus) + 1 == len(graph.edges)
        and not probe(indexed(change(minus)), meta, key)[0],
        "insensitive control",
    )
    require("attack" in probe(indexed(graph), meta, key)[0], "restore")
    owners = {e["subject"]: e["object"] for e in edges if e["role"] == "attack_effect"}
    require(len(owners) == 4 and owners.keys() <= records.keys(), "cohort")
    for k, o in owners.items():
        require(
            o in graph.links(k, "has_rule") and graph.links(o, "supported_by"),
            "ownership",
        )
    for e in edges:
        existing = graph.links(e["subject"], e["predicate"], e["role"])
        if existing and existing != {e["object"]}:
            root = next(k for k, v in owners.items() if v == e["subject"])
            records[root]["conflict"] = "kept " + ",".join(sorted(existing))
    additions = [
        e for e in edges if not graph.links(e["subject"], e["predicate"], e["role"])
    ]
    print("inserted", [e["subject"] for e in additions])
    updated = change(list(graph.edges) + additions)
    g = indexed(updated)
    core = history.prior
    found = core.grants(
        g, core.conditions(g, core.extend(g, history.portfolio.discover(updated, meta)))
    )
    roots = set(reference["retained"])
    require(set(found) == roots, "root drift")
    programs = {k: next(iter(v.values())) for k, (v, _) in found.items() if v}
    for fn in (previous.discover, history_sight.discover, prior.discover):
        more = fn(g, roots, units)
        require(not programs.keys() & more.keys(), "collision")
        programs.update(more)
    hashes = {k: digest(canonical(v)) for k, v in programs.items()}
    old = {k: v for k, v in reference["retained"].items() if v}
    old.update({k: digest(canonical(v)) for k, v in reference["routes"].items()})
    require(len(old) == 42 and old.items() <= hashes.items(), "lost control")
    gains = hashes.keys() - old.keys()
    require(gains <= owners.keys(), "unrelated change")
    for k in owners:
        records[k]["paired_attack"] = found[k][1].get("attack", "inspect construction")
    return dict(
        roots_tested=len(owners),
        inserted=len(additions),
        edges_tested=len(edges),
        preserved=len(old),
        gains=len(gains),
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    family = "srd-gold-only"
    paths = history.inputs(om, Path(sys.argv[1]))
    paths["reaction_protocol"] = paths["protocol"]
    paths["target_protocol"] = om / "Research/preflight/srd-target-scaling.md"
    paths["target_compiler"] = (
        history.portfolio.ROOT / "semantic_lifting/target_scaling.py"
    )
    paths["protocol"] = om / "Research/preflight/srd-touch-action.md"
    paths["reaction_compiler"] = history.portfolio.ROOT / "semantic_lifting/reaction.py"
    paths.update(
        elapsed_protocol=om / "Research/preflight/srd-elapsed-speed.md",
        elapsed_compiler=Path(__file__).resolve().parents[1]
        / "semantic_lifting/elapsed_speed.py",
        factory=Path(os.environ["K"]) / "factory.json",
        saves=Path(os.environ["K"]) / "saves.json",
        index=Path(os.environ["U"]) / "spells/index.json",
    )
    paid = Path(os.environ["B"]) / "apps/live_control_server/services/attack_bundle"
    paths.update(
        touch_runner=Path(previous.__file__),
        touch_compiler=Path("semantic_lifting/touch_action.py"),
        sense_patch=om / "Docs/Plans/RulesGraph/srd-sense-grants.json",
        sense_protocol=om / "Research/preflight/srd-sense-grants.md",
        paid_factory=paid / "factory.json",
        paid_saves=paid / "saves.json",
    )
    sight = Path(os.environ["SIGHT"])
    paths.update(
        roll_patch=om / "Docs/Plans/RulesGraph/srd-roll-grants.json",
        roll_protocol=om / "Research/preflight/srd-roll-grants.md",
        sight_runner=Path(history_sight.__file__),
        sight_compiler=Path("semantic_lifting/sense_grants.py"),
        sight_factory=sight / "factory.json",
        attacks=sight / "catalog.json",
    )
    paths.update(
        roll_compiler=Path(roll_grants.__file__),
        roll_runner=Path(prior.__file__),
        gold_protocol=om / "Research/preflight/srd-gold-only.md",
        reference=Path(os.environ["GOLD_REFERENCE"]),
    )
    paired_run = "GOLD_DIAGNOSTIC" in os.environ
    if paired_run:
        family = "srd-owned"
        paths.update(
            owned=om / "Research/preflight/srd-owned.json",
            diagnostic=Path(os.environ["GOLD_DIAGNOSTIC"]),
        )
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    with (
        TemporaryDirectory() as stage,
        gate.experiment(
            family,
            history.DATA.parent
            / "gold_only"
            / ("owned.json" if paired_run else "plan.json"),
            paths["archive"],
            {
                "graph": "successor",
                "selection": "portfolio",
                "target_scaling": "typed",
                "elapsed": "finite",
                "touch": "composed",
                "senses": "typed",
                "roll_grants": "persistent",
                "diagnosis": "portfolio",
                **({"roles": "owned"} if paired_run else {}),
            },
            frozen,
            check=len(sys.argv) == 2,
            construct=lambda: diagnose(
                paths, Path(stage) / "bundle", Path(stage) / "result"
            ),
        ) as receipt,
    ):
        if len(sys.argv) == 2:
            return
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")

        with open(sys.argv[2], "xb") as target:
            target.write((Path(stage) / "result").read_bytes())
        print(receipt.stem, json.loads(receipt.read_bytes())["measurements"])


if __name__ == "__main__":
    main()
