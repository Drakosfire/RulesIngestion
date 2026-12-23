"""Paired grant comparison. Only the scorer knows control identities."""

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from mechanical_definitions.touch_export import joined
from scripts import reaction_eligibility as history
from scripts import touch_action as previous
from scripts.lifecycle_build import renamed, successor
from scripts.projection_probe import indexed
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.sense_grants import discover, lower
from semantic_lifting.srd_program import Slice


def reject(g, k, u):
    try:
        lower(indexed(g), k, u)
    except Review:
        return 1
    raise AssertionError("unverified grant")


def negatives(graph, key, units):
    g = indexed(graph)
    (owner,) = g.links(key, "has_rule")
    (sense,) = g.links(owner, "uses_concept", "granted_sense")
    n = 0
    for e in g.edges:
        if e["subject"] not in (owner, sense, key):
            continue
        if e["predicate"] == "supported_by":
            n += reject(g, key, dict(units, **{e["object"]: "changed"}))
        elif not e.get("role") or e.get("role") == "granted_sense":
            n += reject(
                Slice(g.nodes, [x for x in g.edges if x != e], g.evidence), key, units
            )
        if e.get("role") == "granted_sense":
            n += reject(
                Slice(g.nodes, g.edges + [dict(e, object="saving_throw")], g.evidence),
                key,
                units,
            )

    def bad(k, **changes):
        return reject(
            Slice({**g.nodes, k: {**g.nodes[k], **changes}}, g.edges, g.evidence),
            key,
            units,
        )

    for feet in (0, True, -10, "120"):
        n += bad(owner, mechanics=dict(g.nodes[owner]["mechanics"], range_feet=feet))
    n += bad(key, duration="Concentration, up to 1 hour")
    n += bad(owner, rider=True)
    for field in ("requires_touch", "requires_willing"):
        n += bad(owner, mechanics={**g.nodes[owner]["mechanics"], field: False})
    n += bad(key, range="Self")
    n += bad(key, level=True)
    n += bad(
        sense, mechanics={**g.nodes[sense]["mechanics"], "requires_within_range": False}
    )
    n += bad(sense, mechanics=dict(g.nodes[sense]["mechanics"], extra=True))
    table = "wizard_level" + str(g.nodes[key]["level"]) + "_spell_list"
    n += bad(table, rows=g.nodes[table]["rows"] * 2)
    if "material_requirement" in g.nodes[key]:
        n += bad(key, material_requirement=None)
    return n


def compare(paths, stage, out):
    state = {}
    metrics = previous.compare(paths, state, stage)
    for file in stage.glob("*.json"):
        require(
            file.read_bytes()
            == (paths["paid_factory"].parent / file.name).read_bytes(),
            "release drift " + file.name,
        )
    roots = state["routes"]
    units = joined(paths["archive"])
    p = history.portfolio
    raw = paths["archive"].read_bytes()
    for name in p.PATCHES:
        raw = successor(
            raw, json.loads((paths["patch"].parent / f"srd-{name}.json").read_bytes())
        )
    raw = history.prior.successor(
        raw, json.loads((paths["patch"].parent / "srd-poison-spray.json").read_bytes())
    )
    for name in ["ignition", *history.CHAIN]:
        raw = successor(raw, json.loads(paths[name].read_bytes()))
    parent = successor(raw, json.loads(paths["patch"].read_bytes()))
    patch = json.loads(paths["sense_patch"].read_bytes())
    enriched = successor(parent, patch)
    release = successor(raw, dict(patch, parent=digest(raw), revision=34))

    def inventory(data):
        g, m = p.project(data, p.descriptor(data))
        g = history.prior.bind(
            g, m, json.loads(paths["bindings"].read_bytes()), Path(os.environ["M32"])
        )
        graph = indexed(g)
        if data != parent:
            core = history.prior
            found = core.grants(
                graph, core.conditions(graph, core.extend(graph, p.discover(g, m)))
            )
            actual = {
                k: digest(canonical(next(iter(v.values())))) if v else ""
                for k, (v, _) in found.items()
            }
            require(actual == roots, "existing program drift")
            timed = previous.discover(graph, roots, units)
            paid = json.loads(paths["paid_saves"].read_bytes())["timed"]
            require(
                {k: digest(canonical(row)) for k, row in timed.items()}
                == {row["action"]: row["program"] for row in paid},
                "timed drift",
            )
        return graph, discover(graph, roots, units)

    _base, before = inventory(parent)
    g, rows = inventory(enriched)
    _, live = inventory(release)
    a, b = "spell_darkvision", "spell_true_seeing"
    for k in (a, b):
        lower(g, k, units)
    require(
        set(before) == {a}
        and set(rows) == {a, b}
        and before[a] == rows[a]
        and rows == live,
        "comparison",
    )
    require(
        len(roots) == 339
        and sum(map(bool, roots.values())) == 37
        and not any(roots[k] for k in [a, b, "spell_longstrider"]),
        "root overlap",
    )
    names = {k: "opaque" + str(i) for i, k in enumerate(sorted(roots))}
    n = 0
    for k, feet, seconds in [(a, 150, 28800), (b, 120, 3600)]:
        (step,) = rows[k]["steps"]
        change = step["change"]
        require(
            (change["feet"], step["seconds"], change["remaining_cycles"])
            == (feet, seconds, seconds // 6),
            "grant",
        )
        (owner,) = g.links(k, "has_rule")
        names.update({owner: names[k] + "-owner", change["sense"]: names[k] + "-sense"})
        n += negatives(g, k, units)
    require(
        rows[b]["steps"][0]["material"] == {"minimum_gp": 25, "consumed": True},
        "consumption",
    )
    require(
        rows[a]["steps"][0]["change"]["capabilities"]
        == {
            "darkness_colors": "shades_of_gray",
            "light_perception": {"Darkness": "Dim Light", "Dim Light": "Bright Light"},
        },
        "darkness",
    )
    require(
        rows[b]["steps"][0]["change"]["capabilities"]
        == {
            "see_in_darkness": ["normal", "magical"],
            "see_invisible": ["creature", "object"],
            "visual_illusion_appearance": "transparent",
            "visual_illusion_save": "automatic_success",
            "discern_true_form": {
                "subjects": ["creature", "object"],
                "requires_seen": True,
                "transformation": "magic",
            },
            "see_into_plane": "ethereal",
        },
        "sight",
    )
    alt = discover(indexed(renamed(g, names)), names.values(), units)
    expected = renamed(Slice({}, [json.loads(canonical(rows))], {}), names).edges[0]
    for row in expected.values():
        row["edges"].sort()
    require(canonical(alt) == canonical(expected), "opaque")
    out.write_bytes(
        canonical(
            {"routes": rows, "graph": digest(enriched), "release": digest(release)}
        )
    )
    return dict(
        metrics,
        sense_roots=len(roots),
        base_grants=len(before),
        successor_grants=len(rows),
        opaque_grants=len(alt),
        rejections_sense=n,
        retained_routes=37 + metrics["gained"],
        release_grants=len(live),
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    family = "srd-sense-grants"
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
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    with (
        TemporaryDirectory() as stage,
        gate.experiment(
            family,
            history.DATA.parent / "sense_grants/plan.json",
            paths["archive"],
            {
                "graph": "successor",
                "selection": "portfolio",
                "target_scaling": "typed",
                "elapsed": "finite",
                "touch": "composed",
                "senses": "typed",
            },
            frozen,
            construct=lambda: compare(
                paths, Path(stage) / "bundle", Path(stage) / "result"
            ),
        ) as receipt,
    ):
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")

        with open(sys.argv[2], "xb") as target:
            target.write((Path(stage) / "result").read_bytes())
        print(receipt.stem, json.loads(receipt.read_bytes())["measurements"])


if __name__ == "__main__":
    main()
