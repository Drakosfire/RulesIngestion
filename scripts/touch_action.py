"""Score a paid timed touch operation and export only verified release bytes."""

import os
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts import elapsed_speed as prior
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.touch_action import wizard_members, lower, discover
from semantic_lifting.target_scaling import ceiling
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.srd_program import Slice
from mechanical_definitions.combat_export import export


def compare(paths, state, output):
    frames = []
    metrics = prior.compare(paths, state, observe=lambda g, u: frames.append((g, u)))
    ((graph, units),) = frames
    g = indexed(graph)
    baseline = state["routes"]
    found = discover(g, baseline, units)
    members = wizard_members(g)
    print("list", len(members), "gains", list(found), flush=True)
    key = "spell_longstrider"
    row = lower(g, key, units, members)
    require(set(found) == {key} and not baseline[key], "gain")
    (step,) = row["steps"]
    require(
        step["change"]["feet"] == 10
        and step["change"]["remaining_cycles"] == 600
        and step["seconds"] == 3600,
        "time",
    )
    require(
        [ceiling(dict(step, base_slot=step["level"]), i) for i in range(1, 10)]
        == list(range(1, 10)),
        "ceilings",
    )

    def rejected(other):
        def project():
            alt = indexed(other)
            lower(alt, key, units, wizard_members(alt))

        return prior.prior.reject(project)

    n = 0
    for k in row["proof"]:
        n += rejected(
            Slice(
                g.nodes,
                [
                    e
                    for e in g.edges
                    if not (e["subject"] == k and e["predicate"] == "supported_by")
                ],
                g.evidence,
            )
        )
    (owner,) = g.links(key, "has_rule")
    table = g.nodes["wizard_list"]
    gaps = {r[0] for r in table["rows"]} - {g.nodes[k]["name"] for k in members}
    require(not gaps and len(members) == len(table["rows"]) == 30, "table coverage")
    for subject, pred, role in [
        (key, "uses_concept", "rider"),
        (owner, "uses_concept", "target"),
        (key, "has_rule", None),
        (key, "uses_concept", "listed_in_not_prepared"),
    ]:
        edge = dict(
            subject=subject, predicate=pred, role=role, object="wizard_alternative"
        )
        n += rejected(Slice(g.nodes, [*g.edges, edge], g.evidence))
    (member,) = [r for r in table["rows"] if r[0] == g.nodes[key]["name"]]
    for k, changes in [
        ("wizard_list", dict(rows=[*table["rows"], member])),
        ("wizard_list", dict(rows=[r for r in table["rows"] if r != member])),
        ("wizard_ability", dict(ability="CHA")),
        (owner, dict(trigger="hit")),
        (key, dict(casting_time="Reaction")),
        (key, dict(components="V")),
        (key, dict(school="other")),
        (key, dict(range="Self")),
        (owner, dict(mechanics={**g.nodes[owner]["mechanics"], "rider": True})),
        (
            "spell_slot_expenditure",
            dict(
                mechanics={
                    **g.nodes["spell_slot_expenditure"]["mechanics"],
                    "slots_spent_on_cast": True,
                }
            ),
        ),
    ]:
        n += rejected(
            Slice({**g.nodes, k: {**g.nodes[k], **changes}}, g.edges, g.evidence)
        )
    n += rejected(
        Slice(
            {**g.nodes, "duplicate": dict(g.nodes[key], id="duplicate")},
            g.edges,
            g.evidence,
        )
    )
    for e in graph.edges:
        if e["subject"] in (key, owner) and e["object"] in (
            owner,
            key,
            "wizard",
            "spell_higher_slot_level",
        ):
            n += rejected(
                Slice(g.nodes, [x for x in graph.edges if x != e], g.evidence)
            )
    names = {k: f"opaque-{i}" for i, k in enumerate(sorted(baseline))}
    other = renamed(graph, names)
    for k in names.values():
        other.nodes[k]["name"] = k
    other.nodes["wizard_list"]["rows"] = [
        ([names[key], *r[1:]] if r == member else r) for r in table["rows"]
    ]
    alt = discover(indexed(other), names.values(), units)
    expected = renamed(Slice({}, [json.loads(canonical(row))], {}), names).edges[0]
    expected["edges"].sort()
    require(
        set(alt) == {names[key]} and canonical(alt[names[key]]) == canonical(expected),
        "identity drift",
    )
    live = export(
        paths["archive"],
        paths["patch"].parent / "srd-poison-spray.json",
        Path(os.environ["REF"]),
        paths["index"],
        output,
    )
    require(canonical(live) == canonical(found), "release graph drift")
    old = json.loads(paths["factory"].read_bytes())
    new = json.loads((output / "factory.json").read_bytes())
    oldrows = old["decision"]["routes"]
    require(
        new["decision"]["routes"][:-1] == oldrows
        and new["decision"]["batch"] == old["decision"]["batch"],
        "factory drift",
    )
    saves = json.loads((output / "saves.json").read_bytes())
    (timed,) = saves.pop("timed")
    require(
        timed["program"] == digest(canonical(row))
        and saves == json.loads(paths["saves"].read_bytes()),
        "catalog drift",
    )
    for path in output.glob("*.json"):
        if path.stem not in ("factory", "saves"):
            require(
                path.read_bytes() == (paths["factory"].parent / path.name).read_bytes(),
                "unexpected change " + path.name,
            )
    print(new["canonical_sha256"], timed["program"], flush=True)
    return dict(
        metrics,
        joined=len(members),
        gained=len(found),
        touch_negatives=n,
        funding_levels=9,
        retained_factory=len(oldrows),
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    family = "srd-touch-action"
    paths = prior.prior.prior.inputs(om, Path(sys.argv[1]))
    paths["reaction_protocol"] = paths["protocol"]
    paths["target_protocol"] = om / "Research/preflight/srd-target-scaling.md"
    paths["target_compiler"] = (
        prior.prior.prior.portfolio.ROOT / "semantic_lifting/target_scaling.py"
    )
    paths["protocol"] = om / "Research/preflight" / (family + ".md")
    paths["reaction_compiler"] = (
        prior.prior.prior.portfolio.ROOT / "semantic_lifting/reaction.py"
    )
    paths.update(
        elapsed_protocol=om / "Research/preflight/srd-elapsed-speed.md",
        elapsed_compiler=Path(__file__).resolve().parents[1]
        / "semantic_lifting/elapsed_speed.py",
        factory=Path(os.environ["K"]) / "factory.json",
        saves=Path(os.environ["K"]) / "saves.json",
        index=Path(os.environ["U"]) / "spells/index.json",
    )
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with (
        TemporaryDirectory() as stage,
        gate.experiment(
            family,
            prior.prior.prior.DATA.parent / "touch_action/plan.json",
            paths["archive"],
            {
                "graph": "successor",
                "selection": "portfolio",
                "target_scaling": "typed",
                "elapsed": "finite",
                "touch": "composed",
            },
            frozen,
            construct=lambda: compare(paths, state, Path(stage) / "bundle"),
        ) as receipt,
    ):
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")
        import shutil

        shutil.copytree(Path(stage) / "bundle", sys.argv[2])
        print(receipt.stem, json.loads(receipt.read_bytes())["measurements"])


if __name__ == "__main__":
    main()
