"""Compare duration and speed projections with the unchanged 339-root baseline."""

import csv
import os
import sys
import json
from pathlib import Path
from collections import Counter
from scripts import target_scaling as prior
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.elapsed_speed import duration, speed
from semantic_lifting.reviewed import Review, require, canonical
from semantic_lifting.srd_program import Slice


def discover(g, roots, units):
    bounds, terms, held = {}, {}, Counter()
    for k in sorted(roots):
        try:
            bounds[k] = duration(g, k, units)
        except Review as exc:
            held[str(exc)] += 1
        try:
            terms[k] = speed(g, k, units)
        except Review:
            pass
    return bounds, terms, held


def compare(paths, state, *, observe=None):
    snapshots = []
    metrics = prior.compare(paths, state, observe=lambda g, u: snapshots.append((g, u)))
    ((graph, units),) = snapshots
    if observe is not None:
        observe(graph, units)
    g = indexed(graph)
    roots = state["routes"]
    bounds, terms, held = discover(g, roots, units)
    print(
        "duration holds",
        len(roots) - len(bounds),
        "missing exact match",
        held["duration evidence"],
    )
    names = {k: f"opaque-{i}" for i, k in enumerate(sorted(roots))}
    other = renamed(graph, names)
    for k in names.values():
        other.nodes[k]["name"] = k
    b, t, _ = discover(indexed(other), names.values(), units)
    for key, term in terms.items():
        for field in term.get("targets", {}).get("fields", {}):
            if field.startswith(key + "."):
                names[field] = names[key] + field[len(key) :]
    for actual, alt in [(bounds, b), (terms, t)]:
        expected = renamed(Slice({}, [actual], {}), names).edges[0]
        require(canonical(expected) == canonical(alt), "identity drift")
    require(
        set(terms) == {"spell_longstrider", "spell_ray_of_frost"}, "speed inventory"
    )
    inc, dec = terms["spell_longstrider"], terms["spell_ray_of_frost"]
    require(
        inc["delta"] == 10
        and inc["duration"]["rounds"] == 600
        and inc["expires"] == "elapsed"
        and dec["delta"] == -10
        and dec["expires"] == "source_next_start",
        "speed transfer",
    )
    negatives = 0
    # Independent scoring in rounds from the audit, never a discovery input.
    audit = {
        r["spell"]: r["duration"]
        for r in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    factors = {"round": 1, "minute": 10, "hour": 600, "day": 14400}
    require(len(bounds) == 207, "duration inventory drift")
    for k, v in bounds.items():
        label = audit[k]
        amount, unit = label.split()[-2:]
        require(
            v["rounds"] == int(amount) * factors[unit.rstrip("s")]
            and v["concentration"] == label.startswith("Concentration")
            and v["maximum"] == ("up to" in label.lower()),
            "wrong duration or obligation",
        )
        negatives += prior.reject(
            duration, g, k, {v["source"]: units[v["source"]] + " altered"}
        )
        wrong = dict(g.nodes[k], duration="2 hours" if label != "2 hours" else "1 hour")
        negatives += prior.reject(
            duration, Slice({**g.nodes, k: wrong}, g.edges, g.evidence), k, units
        )
        negatives += prior.reject(duration, g, k, {})
        require(v["seconds"] == 6 * v["rounds"], "duration units")
    for k in terms:
        for owner in terms[k]["proof"]:
            edges = [
                e
                for e in graph.edges
                if not (e["subject"] == owner and e["predicate"] == "supported_by")
            ]
            negatives += prior.reject(
                speed, Slice(g.nodes, edges, g.evidence), k, units
            )
        (rule,) = g.links(k, "has_rule")
        node = g.nodes[rule]
        field = next(x for x in node["mechanics"] if x.startswith("speed_"))
        for bad in (0, True, -1):
            patch = dict(node, mechanics={**node["mechanics"], field: bad})
            negatives += prior.reject(
                speed, Slice({**g.nodes, rule: patch}, g.edges, g.evidence), k, units
            )
        extra = {"subject": "other", "predicate": "has_rule", "object": rule}
        negatives += prior.reject(
            speed, Slice(g.nodes, [*g.edges, extra], g.evidence), k, units
        )
    for owner, field, value in [
        ("spell_effect_overlap", "same_spell_combines", True),
        ("combat_round_duration", "approx_seconds", 5),
    ]:
        node = g.nodes[owner]
        wrong = dict(node, mechanics={**node["mechanics"], field: value})
        negatives += prior.reject(
            speed,
            Slice({**g.nodes, owner: wrong}, g.edges, g.evidence),
            "spell_longstrider",
            units,
        )
    state.update(durations=bounds, speed=terms)
    return dict(
        metrics,
        durations=len(bounds),
        duration_aliases=len(b),
        speed_terms=len(terms),
        elapsed_negatives=negatives,
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    family = "srd-elapsed-speed"
    paths = prior.prior.inputs(om, Path(sys.argv[1]))
    paths["reaction_protocol"] = paths["protocol"]
    paths["target_protocol"] = om / "Research/preflight/srd-target-scaling.md"
    paths["target_compiler"] = (
        prior.prior.portfolio.ROOT / "semantic_lifting/target_scaling.py"
    )
    paths["protocol"] = om / "Research/preflight" / (family + ".md")
    paths["reaction_compiler"] = (
        prior.prior.portfolio.ROOT / "semantic_lifting/reaction.py"
    )
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        family,
        prior.prior.DATA.parent / "elapsed_speed/plan.json",
        paths["archive"],
        {
            "graph": "successor",
            "selection": "portfolio",
            "target_scaling": "typed",
            "elapsed": "finite",
        },
        frozen,
        construct=lambda: compare(paths, state),
    ) as receipt:
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")
        with Path(sys.argv[2]).open("xb") as out:
            out.write(canonical(state))
        print(receipt.stem, json.loads(receipt.read_bytes())["measurements"])


if __name__ == "__main__":
    main()
