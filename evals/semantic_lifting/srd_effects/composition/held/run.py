"""Frozen H4 comparison. Never pass catalog, identity expectations or cases to compile_all."""

import csv
import json
import os
import sys
from pathlib import Path

from scripts import common_compile, common_parity, common_study
from scripts.common_scan import REVISION
from scripts.lifecycle_build import renamed
from semantic_lifting.candidates import indexed
from semantic_lifting.common_program import compile_all
from semantic_lifting.common_terms import with_locations
from semantic_lifting.compose import lifetime
from semantic_lifting.damage import Damage
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice
from semantic_lifting import target_scaling
from .overlay import HERE, EARLIER, enrich, proposals

TABLES = HERE.parents[1] / "spell_coverage/results"
FAMILY = "h4-held-graph"


def inventory():
    with (TABLES / "common.csv").open() as f:
        rows = list(csv.DictReader(f))
    sets = [
        {r["spell"] for r in rows if r["status"] == s}
        for s in ("constructed", "partial", "held")
    ]
    require(
        list(map(len, sets)) == [55, 2, 282]
        and len(set.union(*sets)) == len(rows) == 339,
        "inventory",
    )
    return sets


def observe(view, key, units):
    # Report reusable behaviors independently of the first compiler stop.
    r = Damage(view, {})
    try:
        life = lifetime(r, key, r.node(key), units)
        clock = life["rounds"] if life else "instant"
    except Review as e:
        clock = str(e)
    except KeyError as e:
        # The baseline contains physical locators without associated text.
        if not str(e.args[0]).startswith("pdf:") and e.args[0] != "duration":
            raise
        clock = "unresolved source header"
    try:
        profile = target_scaling.project(view, key)
    except Review as e:
        return clock, str(e)
    level = view.nodes[key]["level"]
    values = [target_scaling.ceiling(profile, i) for i in range(level, 10)]
    require(values == list(range(1, 11 - level)), "target counts")
    for slot in (level - 1, 10, True):
        try:
            target_scaling.ceiling(profile, slot)
        except Review:
            continue
        raise AssertionError("illegal slot")
    return clock, values


def protect(current, reference, holds, base, partial):
    require(
        canonical({k: current.get(k) for k in reference}) == canonical(reference),
        "prior proof or program changed",
    )
    for key in partial:
        require(holds[key] == base[key], "partial changed")


def arm(graph, units, prior, ids, held, partial):
    programs, holds = compile_all(graph, units)
    require(holds.keys() == ids, "lost roots")
    protect(programs, prior["rows"], holds, prior["holds"], partial)
    names, other = common_compile.opaque(graph, sorted(ids))
    alternate, stops = compile_all(other, units)
    expected = renamed(
        Slice({k: r["program"] for k, r in programs.items()}, [], {}), names
    )
    require(
        canonical(expected.nodes)
        == canonical({k: r["program"] for k, r in alternate.items()})
        and set(stops) == set(names.values()),
        "identity dependence",
    )
    view = indexed(with_locations(graph))
    alias = indexed(with_locations(other))
    results = {}
    for key in sorted(held):
        errors = holds[key]
        readers = [k for k in errors if k.startswith("semantic_lifting.")]
        require(
            set(readers)
            == {k for k in stops[names[key]] if k.startswith("semantic_lifting.")},
            "reader change",
        )
        clock, counts = observe(view, key, units)
        shadow = observe(alias, names[key], units)
        for value, opaque in zip((clock, counts), shadow, strict=True):
            require(
                (isinstance(value, str) and isinstance(opaque, str)) or value == opaque,
                "opaque components",
            )
        owners = sorted(view.links(key, "has_rule"))
        refs = set().union(*(view.links(o, "supported_by") for o in [key, *owners]))
        results[key] = dict(
            readers=sorted(readers),
            errors=errors,
            clock=clock,
            capacity=counts,
            owners=owners,
            anchors=len(refs),
            unverified=len(refs - view.evidence.keys()),
        )
    return programs, results


def controls(g, units, reference):
    # The same compiler must lose real programs after removing their entry
    # relationships and get the identical proof back after restoration.
    names = {
        "spell_phantasmal_killer",
        "spell_blindness_deafness",
        "spell_vampiric_touch",
    }
    view = indexed(g)
    owners = set().union(*(view.links(k, "has_rule") for k in names))
    nodes = {
        k: ({f: v for f, v in n.items() if f != "semantics"} if k in owners else n)
        for k, n in g.nodes.items()
    }
    edges = [
        e
        for e in g.edges
        if not (e["subject"] in names and e.get("role") == "attack_effect")
    ]
    cut, _ = compile_all(Slice(nodes, edges, g.evidence), units)
    require(
        reference.keys() - cut.keys() == names
        and canonical(cut)
        == canonical({k: v for k, v in reference.items() if k not in names}),
        "omission",
    )
    return sorted(names)


def write(path, data):
    with path.open("xb") as f:
        f.write(data)


def run(paths, out, pins):
    baseline = json.loads(paths["evidence"].read_bytes())
    raw = paths["revision"].read_bytes()
    src = json.loads(raw)["graph"]["sources"]
    g, units = read_gold(raw, REVISION)
    complete, partial, held = inventory()
    ids = complete | partial | held
    rows = proposals()
    require(held == rows.keys(), "cohort mismatch")
    control, holds = compile_all(g, units)
    prior = dict(
        revision=REVISION,
        rows=control,
        holds={k: v for k, v in holds.items() if k not in complete},
    )
    require(
        holds.keys() == ids
        and baseline["graph"] == REVISION
        and digest(canonical(prior)) == baseline["programs"],
        "wrong reference",
    )
    require(
        {k for k, v in control.items() if not v["program"]["held"]} == complete,
        "wrong protected set",
    )
    removed = controls(g, units, control)
    base = indexed(with_locations(g))
    report = dict(
        parent=REVISION,
        baseline={k: observe(base, k, units) for k in sorted(held)},
        arms={},
    )
    for label, detailed in (("entry", False), ("full", True)):
        edited, count = enrich(g, units, rows, detailed=detailed)
        stamp = digest(
            canonical(
                [
                    pins[p]
                    for p in (
                        "additions.json",
                        "assertions.psv",
                        "links.json",
                        "overlay.py",
                    )
                ]
                + [label]
            )
        )
        candidate = project_gold(
            edited, units, release=src["release"], overlays=[*src["overlays"], stamp]
        )
        sha = digest(candidate)
        write(out.with_suffix("." + label + ".gold"), candidate)
        graph, text = read_gold(candidate, sha)
        require(
            text == units and graph.evidence == g.evidence and sha != REVISION,
            "source change",
        )
        programs, observations = arm(graph, text, prior, ids, held, partial)
        write(
            out.with_suffix("." + label + ".json"),
            canonical(dict(rows=programs, observations=observations)),
        )
        require(not programs.keys() & held, "new candidate needs independent replay")
        require(
            all(len(v["readers"]) == 1 and v["anchors"] for v in observations.values()),
            "missing reader or provenance",
        )
        report["arms"][label] = dict(
            revision=sha, facts=count, observations=observations
        )
    output = out.with_suffix(".compiled")
    write(output, canonical(dict(rows=programs)))
    replay, counts = common_parity.qualify(dict(paths, programs=output), out)
    require(canonical(replay) == canonical(baseline["parity"]), "behavior regression")
    report.update(replay=digest(canonical(replay)), removed_and_restored=removed)
    return report, dict(
        roots=len(ids),
        edited=len(rows),
        qualified=len(observations),
        preserved=len(complete),
        partial=len(partial),
        opaque=len(ids),
        restored=len(removed),
        settled=counts["settled"],
        refused=counts["holds"],
        provenance=sum(r["anchors"] for r in observations.values()),
        facts=count,
    )


def freeze(gate, paths):
    pins = common_study.freeze(
        gate, {k: v for k, v in paths.items() if k != "evidence"}
    )
    for p in (
        EARLIER,
        TABLES / "common.csv",
        TABLES / "closure.csv",
        Path(os.environ["OM"]) / "Research/preflight/srd-held.md",
        HERE / "assertions.psv",
        HERE / "links.json",
        HERE / "overlay.py",
        Path(__file__),
    ):
        pins[p.name] = gate.digest(p)
    return pins


def main():
    sys.path.insert(0, os.environ["OM"])
    from Research.preflight import gate

    paths = dict(
        common_study.locations(),
        evidence=Path(os.environ["U"]) / "h4-common-rebuild-17",
    )
    pins = freeze(gate, paths)
    data = {}

    def construct():
        report, metrics = run(paths, Path(sys.argv[1]), pins)
        require(freeze(gate, paths) == pins, "input drift")
        data.update(report)
        return metrics

    with gate.experiment(
        FAMILY,
        HERE / "plan.json",
        paths["evidence"],
        {"relationships": "owned"},
        pins,
        check=len(sys.argv) == 1,
        construct=construct,
    ) as receipt:
        if receipt:
            raw = canonical(data)
            write(Path(sys.argv[1]), raw)
            print(receipt.stem, digest(raw), gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
