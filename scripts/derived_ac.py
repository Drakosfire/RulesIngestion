"""Verify the recipient release before adding an independently replayed AC family."""

from scripts import recipient_transfer as baseline
from scripts.recipient_transfer import (
    history,
    previous,
    history_sight,
    prior,
    roll_grants,
    base,
    control,
    recipient,
    recipient_export,
)
from semantic_lifting.reviewed import require, digest, canonical, Review
from scripts.projection_probe import indexed
from scripts.lifecycle_build import renamed
from semantic_lifting.srd_program import Slice
from mechanical_definitions.touch_export import joined
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import os


def diagnose(paths, stage, out):
    from semantic_lifting import derived_ac as ac

    metrics = baseline.diagnose(paths, stage, out)
    require(out.read_bytes() == paths["ac_reference"].read_bytes(), "44 control drift")
    before = json.loads(out.read_bytes())
    graph, meta = base.portfolio(paths, json.loads(paths["reference"].read_bytes()))
    units = joined(paths["archive"])
    old = json.loads(paths["transfer"].read_bytes())
    patch = json.loads(paths["ac_patch"].read_bytes())
    require(patch["parent_overlay"] == digest(paths["transfer"].read_bytes()), "parent")
    graph = recipient.join_headers(
        ac.extend(graph, old), old["joins"], units, meta["pdf"]
    )
    roots = {k for k, n in graph.nodes.items() if n.get("kind") == "Spell"}
    require(
        len(roots) == 339 and not ac.discover(indexed(graph), roots, units), "control"
    )
    updated = ac.extend(graph, patch)
    g = indexed(updated)
    rows = ac.discover(g, roots, units)
    require(len(rows) == 2 and rows.keys() <= set(before["held"]), "held roots")
    names = {k: f"root-{i}" for i, k in enumerate(sorted(roots))}
    checks = 0
    for k in sorted(rows):
        owner = g.concept(k, "derived_defense")
        names[owner] = f"owner-{len(names)}"
        single = dict(
            patch,
            edges=[e for e in patch["edges"] if e["subject"] in (k, owner)],
            nodes=[n for n in patch["nodes"] if n["id"] in (owner, "armor_class")],
        )
        require(
            ac.discover(indexed(ac.extend(graph, single)), roots, units)
            == {k: rows[k]},
            "coupled programs",
        )
        for subject, role in [
            (k, "single_recipient"),
            (owner, "overlap_policy"),
            (k, "casting_ability"),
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
                ac.lower(bad, k, units)
            except Review:
                checks += 1
            else:
                raise ValueError("missing dependency admitted")
    alt = ac.discover(
        indexed(renamed(updated, names)), {names[k] for k in roots}, units
    )
    expected = renamed(Slice({}, [json.loads(canonical(rows))], {}), names).edges[0]
    for row in expected.values():
        row["edges"].sort()
    require(canonical(alt) == canonical(expected), "opaque drift")
    retained = {
        **before["retained"],
        **{k: digest(canonical(v)) for k, v in before["routes"].items()},
    }
    require(
        len(retained) == 44
        and canonical(recipient.discover(g, roots, units))
        == canonical(before["routes"]),
        "recipient regression",
    )
    core = history.prior
    found = core.grants(
        g, core.conditions(g, core.extend(g, history.portfolio.discover(updated, meta)))
    )
    programs = {k: next(iter(v.values())) for k, (v, _) in found.items() if v}
    for fn in (previous.discover, history_sight.discover, prior.discover):
        more = fn(g, roots, units)
        require(not programs.keys() & more.keys(), "collision")
        programs.update(more)
    require(
        {k: digest(canonical(v)) for k, v in programs.items()} == before["retained"],
        "program drift",
    )
    held = sorted(set(before["held"]) - rows.keys())
    out.write_bytes(
        canonical(
            dict(routes=rows, retained=retained, partial=before["partial"], held=held)
        )
    )
    return dict(
        metrics,
        ac_roots=len(rows),
        ac_opaque=len(alt),
        ac_rejections=checks,
        prior_unchanged=len(retained),
        remaining_ac=len(held),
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
    family = "srd-derived-ac"
    paths.update(
        recipient=om / "Docs/Plans/RulesGraph/srd-recipient.json",
        diagnostic_runner=Path(base.__file__),
        diagnostic=Path(os.environ["GOLD_DIAGNOSTIC"]),
    )
    paths.update(
        transfer=om / "Docs/Plans/RulesGraph/srd-recipient-transfer.json",
        control=Path(os.environ["RECIPIENT_CONTROL"]),
        recipient_runner=Path(control.__file__),
        recipient_compiler=Path(recipient.__file__),
        recipient_export=Path(recipient_export.__file__),
    )
    paths.update(
        ac_patch=om / "Docs/Plans/RulesGraph/srd-derived-ac.json",
        ac_reference=Path(os.environ["AC_REFERENCE"]),
        transfer_runner=Path(baseline.__file__),
    )
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    with (
        TemporaryDirectory() as stage,
        gate.experiment(
            family,
            history.DATA.parent / "derived_ac/plan.json",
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
                "transfer": "graph",
                "derived_ac": "projected",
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
