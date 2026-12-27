"""Preflight and replay for graph-authored contributions to the common program."""

import json
import os
import sys
from pathlib import Path

from scripts import common_study, common_compile, common_parity
from scripts.common_scan import REVISION
from scripts.lifecycle_build import renamed
from semantic_lifting.candidates import indexed
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.srd_program import Slice
from semantic_lifting.common_program import compile_all
from semantic_lifting.reviewed import canonical, digest, require
from ..held.run import inventory, write, TABLES

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["P"])
OLD = Path(os.environ["T"])
FAMILY = "h4-contributions-verified"
sys.path.insert(0, os.environ["OM"])
from Research.preflight import gate  # noqa:E402


def paths():
    return dict(
        common_study.locations(),
        previous=OLD / "third17",
        held=OLD / "third17.full.gold",
        original=Path(os.environ["U"]) / "h4-common-rebuild-17.compiled",
        behavior=Path(os.environ["U"]) / "h4-common-rebuild-17",
        diagnostic=OLD / "check17",
    )


def frozen(stage):
    pins = common_study.freeze(gate, paths())
    files = [
        HERE / "development.json",
        HERE / "study.py",
        HERE / "adversarial.py",
        TABLES / "transfer.csv",
        Path(os.environ["OM"]) / "Research/preflight/srd-contributions.md",
    ]
    if stage != "terms":
        files.extend(
            [
                HERE / "behavior.py",
                ROOT / "target/debug/composition-probe",
                HERE / "examples.json",
            ]
        )
    if stage == "transfer":
        files.extend([HERE / "withheld.json", ROOT / "final17"])
    pins.update({p.name: gate.digest(p) for p in files})
    return pins


def overlay(p, stage, roots):
    # Copy only the agreed roots and their own rules for development.
    full = p["held"].read_bytes()
    old = gate.load(p["previous"])["arms"]["full"]
    prior = p["revision"].read_bytes()
    before, units = read_gold(prior, REVISION)
    treatment, text = read_gold(full, old["revision"])
    require(text == units and treatment.evidence == before.evidence, "source drift")
    if stage == "transfer":
        g = treatment
        parent = full
    else:
        view = indexed(treatment)
        owners = roots.union(*(view.links(k, "has_rule") for k in roots))
        nodes = {**before.nodes, **{o: treatment.nodes[o] for o in owners}}
        edges = [e for e in before.edges if e["subject"] not in owners]
        edges.extend(e for e in treatment.edges if e["subject"] in owners)
        g = Slice(nodes, edges, before.evidence)
        parent = prior
    src = json.loads(parent)["graph"]["sources"]
    patch = gate.load(HERE / "development.json")
    view = indexed(g)
    for k, attrs in patch["fields"].items():
        require(view.links(k, "supported_by"), "unwitnessed claim")
        for path, value in attrs.items():
            fields = g.nodes[k]
            *parents, name = path.split(".")
            for branch in parents:
                fields = fields[branch]
            require(name not in fields, "duplicate")
            fields[name] = value
    for e in patch["links"]:
        require(
            e["object"] in g.nodes and e["subject"] in g.nodes and e not in g.edges,
            "bad link",
        )
        g.edges.append(e)
    raw = project_gold(
        g,
        units,
        release=src["release"],
        overlays=[*src["overlays"], digest(canonical([digest(full), patch]))],
    )
    graph, units = read_gold(raw, digest(raw))
    return graph, units, raw


def measure(stage, out):
    p = paths()
    complete, partial, held = inventory()
    roots = set(gate.load(HERE / "development.json")["cohort"])
    require(len(roots) == 8 and roots <= held, "controls")
    graph, units, raw = overlay(p, stage, roots)
    write(out.with_suffix(".gold"), raw)
    old = gate.load(p["original"])["rows"]
    require(
        gate.digest(p["original"]) == gate.load(p["behavior"])["programs"], "reference"
    )
    rows, stops = compile_all(graph, units)
    write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    require(stops.keys() == complete | partial | held, "inventory")
    protected = {k: rows.get(k) for k in old}
    require(
        canonical(old) == canonical(protected)
        and set(rows).intersection(partial) == old.keys() & partial,
        "prior actions",
    )
    fresh = rows.keys() - old.keys()
    for k in sorted(roots - fresh):
        print(k, stops[k])
    require(
        roots <= fresh and all(not rows[k]["program"]["held"] for k in fresh),
        "incomplete controls",
    )
    if stage != "transfer":
        require(fresh == roots, "withheld leak")
    from .adversarial import exercise

    controls = exercise(graph, units, rows, roots)
    ids, copy = common_compile.opaque(graph, sorted(stops))
    other, _ = compile_all(copy, units)
    expected = renamed(Slice({k: r["program"] for k, r in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({k: r["program"] for k, r in other.items()}),
        "identity dependence",
    )
    report = dict(
        graph=digest(raw),
        programs={k: v["sha256"] for k, v in rows.items()},
        new=sorted(fresh),
        development=sorted(roots),
    )
    metrics = dict(
        roots=len(stops),
        protected=len(complete),
        opaque=len(rows),
        development=len(roots),
    )
    metrics["negative_graph"] = controls
    report["negative_graph"] = controls
    if stage != "terms":
        from .behavior import validate

        p["probe"] = ROOT / "target/debug/composition-probe"
        write(out.with_suffix(".protected"), canonical(dict(rows=protected)))
        parity, counts = common_parity.qualify(
            dict(p, programs=out.with_suffix(".protected")), out
        )
        require(
            canonical(parity) == canonical(gate.load(p["behavior"])["parity"]),
            "old behavior changed",
        )
        report["parity"] = digest(canonical(parity))
        report["cases"], extra = validate(p, rows, other, ids, fresh, stage)
        metrics.update(extra, settled=counts["settled"])
    if stage == "transfer":
        previous = gate.load(ROOT / "final17")
        require(
            all(
                report["programs"].get(k) == v for k, v in previous["programs"].items()
            ),
            "development drift",
        )
        require(
            all(report["cases"][k] == v for k, v in previous["cases"].items()),
            "development results",
        )
        isolated = gate.load(p["diagnostic"])["isolated"]
        require(
            len(isolated) == 31
            and all(
                not any(
                    s in ("incomplete ownership", "ambiguous or orphan owner")
                    for s in stops[k].values()
                )
                for k in isolated
            ),
            "ownership",
        )
        metrics.update(
            ownership=len(isolated), held=len(held), transfers=len(fresh - roots)
        )
        report["stops"] = {k: stops[k] for k in sorted(held - fresh)}
    return report, metrics


def main():
    stage = sys.argv[1]
    pins = frozen(stage)

    def construct():
        out = Path(sys.argv[2])
        report, metrics = measure(stage, out)
        require(frozen(stage) == pins, "input drift")
        write(out, canonical(report))
        return metrics

    actual = (
        {"composition": pins["implementation"]}
        if stage != "transfer"
        else {"graph": pins["held"]}
    )
    with gate.experiment(
        FAMILY + "-" + stage,
        HERE / (stage + ".json"),
        paths()["previous"] if stage != "transfer" else ROOT / "final17",
        actual,
        pins,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.digest(sys.argv[2]),
                gate.load(receipt)["measurements"],
            )


if __name__ == "__main__":
    main()
