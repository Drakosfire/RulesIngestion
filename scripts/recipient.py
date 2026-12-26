"""Offline-only diagnostics. Never route an action using these labels."""

from scripts import roll_grants as prior
from semantic_lifting import (
    roll_grants,
)
from semantic_lifting.reviewed import Review, require, canonical, digest
from scripts.projection_probe import indexed
from mechanical_definitions.touch_export import joined
from scripts.roll_grants import history, previous, history_sight
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import os


from scripts import gold_only as base
from scripts.lifecycle_build import renamed
from semantic_lifting import recipient
from semantic_lifting.srd_program import Slice


def qualify(graph, roots, units):
    g = indexed(graph)
    rows = recipient.discover(g, roots, units)
    require(rows, "missing programs")
    names = {k: f"opaque-{i}" for i, k in enumerate(sorted(roots))}
    for key in sorted(rows):
        for o in sorted(g.links(key, "has_rule")):
            names[o] = f"owner-{len(names)}"
    alt = recipient.discover(
        indexed(renamed(graph, names)), set(names[k] for k in roots), units
    )
    expected = renamed(Slice({}, [json.loads(canonical(rows))], {}), names).edges[0]
    for row in expected.values():
        row["edges"].sort()
    require(canonical(alt) == canonical(expected), "opaque drift")
    checks = 0
    for key in rows:
        owner = g.concept(key, "recurring_save")
        for subject, role in [
            (key, "recurring_save"),
            (owner, "recipient_growth"),
            (owner, "failed_save_condition"),
        ]:
            bad = indexed(
                Slice(
                    g.nodes,
                    [
                        e
                        for e in g.edges
                        if not (e["subject"] == subject and e.get("role") == role)
                    ],
                    g.evidence,
                )
            )
            try:
                recipient.lower(bad, key, units)
            except Review:
                checks += 1
            else:
                raise ValueError("accepted broken ownership")
    return rows, checks


def diagnose(paths, stage, out):
    patch = json.loads(paths["recipient"].read_bytes())
    reference = json.loads(paths["reference"].read_bytes())
    graph, meta = base.portfolio(paths, reference)
    units = joined(paths["archive"])
    roots = set(reference["retained"])
    require(not recipient.discover(indexed(graph), roots, units), "unexpected control")
    require(patch["parent"] == reference["graph"], "parent")
    nodes = graph.nodes.copy()
    for attrs in patch["nodes"]:
        k = attrs["id"]
        require(attrs.keys() & nodes[k].keys() == {"id"}, "overwrite")
        nodes[k] = {**nodes[k], **attrs}
    updated = recipient.join_headers(
        Slice(nodes, list(graph.edges) + patch["edges"], graph.evidence),
        patch["joins"],
        units,
        meta["pdf"],
    )
    rows, checks = qualify(updated, roots, units)
    require(rows.keys() <= set(reference["held"]), "collision")
    metrics = base.diagnose(
        {k: v for k, v in paths.items() if k != "diagnostic"}, stage, out
    )
    require(out.read_bytes() == paths["diagnostic"].read_bytes(), "diagnostic drift")
    g = indexed(updated)
    core = history.prior
    found = core.grants(
        g, core.conditions(g, core.extend(g, history.portfolio.discover(updated, meta)))
    )
    programs = {k: next(iter(v.values())) for k, (v, _) in found.items() if v}
    for fn in (previous.discover, history_sight.discover, prior.discover):
        more = fn(g, roots, units)
        require(not programs.keys() & more.keys(), "collision")
        programs.update(more)
    old = {k: v for k, v in reference["retained"].items() if v}
    old.update({k: digest(canonical(v)) for k, v in reference["routes"].items()})
    require(
        old == {k: digest(canonical(v)) for k, v in programs.items()},
        "prior route drift",
    )
    out.write_bytes(
        canonical(
            dict(
                routes=rows,
                retained=old,
                partial=reference["partial"],
                held=sorted(set(reference["held"]) - rows.keys()),
            )
        )
    )
    return dict(
        metrics,
        discovered=len(rows),
        opaque_retries=len(rows),
        recipient_rejections=checks,
        retained_hashes=len(old),
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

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
    family = "srd-recipient"
    paths.update(
        recipient=om / "Docs/Plans/RulesGraph/srd-recipient.json",
        diagnostic_runner=Path(base.__file__),
        diagnostic=Path(os.environ["GOLD_DIAGNOSTIC"]),
    )
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    with (
        TemporaryDirectory() as stage,
        gate.experiment(
            family,
            history.DATA.parent / "recipient/plan.json",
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
                "recipient": "recurring",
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
