"""Paired grant comparison. Only the scorer knows control identities."""

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from mechanical_definitions.touch_export import joined
from scripts import reaction_eligibility as history
from scripts import touch_action as previous
from scripts import sense_grants as history_sight
from semantic_lifting.reviewed import require
from scripts.lifecycle_build import successor, renamed
from scripts.projection_probe import indexed
from semantic_lifting.roll_grants import lower, discover
from semantic_lifting.reviewed import canonical, digest, Review
from semantic_lifting.srd_program import Slice
import csv


def negatives(g, key, units):
    checks = 0

    def reject(other, u=units):
        nonlocal checks
        try:
            lower(indexed(other), key, u)
        except Review:
            checks += 1
            return
        raise AssertionError("invalid roll grant accepted")

    material = "spell_component_material"
    nodes = dict(g.nodes)
    nodes[material] = dict(
        nodes[material],
        mechanics=dict(
            nodes[material]["mechanics"], consumed_only_if_description_says=False
        ),
    )
    reject(Slice(nodes, g.edges, g.evidence))
    reject(
        Slice(
            g.nodes,
            [
                e
                for e in g.edges
                if not (e["subject"] == key and e["object"] == material)
            ],
            g.evidence,
        )
    )
    rules = g.links(key, "has_rule")
    for edge in g.edges:
        if edge["object"] in rules and edge.get("role") in (
            "roll_bonus",
            "roll_penalty",
            "bonus_die",
            "penalty_die",
        ):
            reject(Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence))
        if edge["subject"] not in rules | {key}:
            continue
        if edge["predicate"] == "supported_by":
            reject(g, dict(units, **{edge["object"]: "changed"}))
        elif edge["predicate"] == "has_rule" or edge.get("role", "").startswith(
            "recipient_"
        ):
            reject(Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence))
            if edge["predicate"] != "has_rule":
                reject(
                    Slice(
                        g.nodes,
                        [*g.edges, dict(edge, object="attack_roll")],
                        g.evidence,
                    )
                )
    for node in rules:
        fields = g.nodes[node]["mechanics"]
        for k in fields:
            modified = dict(g.nodes)
            modified[node] = dict(modified[node], mechanics={**fields, k: False})
            reject(Slice(modified, g.edges, g.evidence))
    reject(
        Slice(
            {**g.nodes, key: dict(g.nodes[key], duration="Instantaneous")},
            g.edges,
            g.evidence,
        )
    )
    return checks


def compare(paths, stage, out):
    metrics = history_sight.compare(paths, stage, stage.parent / "sight")
    reference = json.loads((stage.parent / "sight").read_bytes())
    factory = json.loads(paths["sight_factory"].read_bytes())["decision"]["routes"]
    attacks = json.loads(paths["attacks"].read_bytes())["rows"]
    old = {r["id"] for r in factory} | {r["action"] for r in attacks}
    roots = {r["spell"] for r in csv.DictReader(paths["audit"].open())}
    require(len(roots) == 339 and len(old) == 40 and old < roots, "baseline")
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
    require(
        digest(enriched) == reference["graph"]
        and digest(release) == reference["release"],
        "parent drift",
    )
    additions = json.loads(paths["roll_patch"].read_bytes())
    after = successor(enriched, additions)
    live = successor(release, dict(additions, parent=digest(release), revision=35))

    def inventory(data):
        graph, meta = p.project(data, p.descriptor(data))
        graph = history.prior.bind(
            graph,
            meta,
            json.loads(paths["bindings"].read_bytes()),
            Path(os.environ["M32"]),
        )
        g = indexed(graph)
        core = history.prior
        found = core.grants(
            g, core.conditions(g, core.extend(g, p.discover(graph, meta)))
        )
        hashes = {
            k: digest(canonical(next(iter(v.values())))) if v else ""
            for k, (v, _) in found.items()
        }
        for fn in (previous.discover, history_sight.discover):
            for k, v in fn(g, roots, units).items():
                require(not hashes[k], "collision")
                hashes[k] = digest(canonical(v))
        require(
            set(hashes) == roots and {k for k, v in hashes.items() if v} == old,
            "retained",
        )
        return g, hashes, discover(g, roots, units)

    _, baseline, before = inventory(enriched)
    g, retained, rows = inventory(after)
    _, released, export = inventory(live)
    require(retained == baseline == released, "program drift")
    require(
        not before and rows == export and not old.intersection(rows),
        "paired projection",
    )
    names = {k: f"opaque-{i}" for i, k in enumerate(sorted(roots))}
    checks = 0
    for k, die, save in [("spell_bless", 4, None), ("spell_bane", -4, "Charisma")]:
        route = lower(g, k, units)
        step = route["steps"][0]
        require(
            (
                step["signed_die"],
                step["save"],
                step["rounds"],
                step["base_targets"],
                step["extra_targets_per_slot"],
            )
            == (die, save, 10, 3, 1),
            "control",
        )
        for i, rule in enumerate(sorted(g.links(k, "has_rule"))):
            names[rule] = names[k] + f"-rule-{i}"
        checks += negatives(g, k, units)
    alt = discover(indexed(renamed(g, names)), [names[k] for k in roots], units)
    expected = renamed(Slice({}, [json.loads(canonical(rows))], {}), names).edges[0]
    for r in expected.values():
        r["edges"].sort()
    require(len(rows) == 2 and canonical(alt) == canonical(expected), "alias drift")
    partial = {
        r["spell"]
        for r in csv.DictReader(paths["prior"].open())
        if r["status"] in ("lifecycle only", "initial only")
    } - old
    require(len(partial) == 1, "remaining partial")
    require(partial <= roots - old - rows.keys(), "partial")
    held = roots - old - rows.keys() - partial
    out.write_bytes(
        canonical(
            dict(
                graph=digest(after),
                release=digest(live),
                routes=rows,
                retained=retained,
                partial=sorted(partial),
                held=sorted(held),
            )
        )
    )
    return dict(
        metrics,
        roots_checked=len(roots),
        retained_programs=len(old),
        roll_routes=len(rows),
        opaque_roll_routes=len(alt),
        negative_roll_checks=checks,
        release_roll_routes=len(export),
        partial=len(partial),
        held=len(held),
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    family = "srd-roll-grants"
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
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    with (
        TemporaryDirectory() as stage,
        gate.experiment(
            family,
            history.DATA.parent / "roll_grants/plan.json",
            paths["archive"],
            {
                "graph": "successor",
                "selection": "portfolio",
                "target_scaling": "typed",
                "elapsed": "finite",
                "touch": "composed",
                "senses": "typed",
                "roll_grants": "persistent",
            },
            frozen,
            check=len(sys.argv) == 2,
            construct=lambda: compare(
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
