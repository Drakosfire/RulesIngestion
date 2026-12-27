"""Reopen contribution Gold with additive owner-backed claims. No inferred execution."""

import os
import sys
import json
from pathlib import Path
from copy import deepcopy
from scripts import common_study, common_compile, common_parity
from scripts.lifecycle_build import renamed
from semantic_lifting import activation, areas
from semantic_lifting.common_terms import with_locations
from semantic_lifting.candidates import indexed
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.srd_program import Slice
from semantic_lifting.common_program import compile_all
from semantic_lifting.reviewed import Review, canonical, digest, require
from ..held.run import write, TABLES
from ..contributions import study as old
from ..contributions.behavior import validate as previous

gate = old.gate
HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["Z"])
BASE = old.ROOT / "transfer17"
FAMILY = "h4-persistent-areas"


def paths():
    return dict(
        old.paths(),
        baseline=BASE,
        area_base=BASE.with_suffix(".gold"),
        earlier=BASE.with_suffix(".compiled"),
    )


def frozen(stage):
    pins = common_study.freeze(gate, paths())
    files = [
        HERE / "development.json",
        HERE / "study.py",
        TABLES / "contributions.csv",
        Path(os.environ["OM"]) / "Research/preflight/srd-areas.md",
    ]
    if stage != "terms":
        files.extend(
            [
                ROOT / "target/debug/composition-probe",
                HERE / "behavior.py",
                HERE / "examples.json",
                old.HERE / "behavior.py",
                old.HERE / "examples.json",
                old.HERE / "withheld.json",
            ]
        )
    if stage == "transfer":
        files.extend(
            [HERE / "held-fields.json", HERE / "additional.json", ROOT / "proof17"]
        )
    pins.update(
        {
            ("prior-" if f.parent == old.HERE else "") + f.name: gate.digest(f)
            for f in files
        }
    )
    return pins


def overlay(p, stage):
    parent = p["area_base"].read_bytes()
    g, units = read_gold(parent, gate.load(BASE)["graph"])
    patches = [gate.load(HERE / "development.json")]
    if stage == "transfer":
        patches.append(gate.load(HERE / "held-fields.json"))
    view = indexed(g)
    for patch in patches:
        for k, attrs in patch["fields"].items():
            require(view.links(k, "supported_by"), "missing support")
            for path, v in attrs.items():
                *parents, leaf = path.split(".")
                fields = g.nodes[k]
                for x in parents:
                    fields = fields[x]
                require(leaf not in fields, "overwrite")
                fields[leaf] = v
        for edge in patch["links"]:
            require(
                edge not in g.edges
                and edge["subject"] in g.nodes
                and edge["object"] in g.nodes,
                "link",
            )
            g.edges.append(edge)
    src = json.loads(parent)["graph"]["sources"]
    raw = project_gold(
        g,
        units,
        release=src["release"],
        overlays=[*src["overlays"], *[digest(canonical(x)) for x in patches]],
    )
    graph, text = read_gold(raw, digest(raw))
    require(text == units and graph.evidence == g.evidence, "evidence changed")
    return graph, text, raw


def check_graph(graph, units, fresh):
    g = indexed(with_locations(graph))
    count = 0
    for k in sorted(fresh):
        for o in g.links(k, "has_rule"):
            original = g.nodes[o]
            for f in list(original["mechanics"]) + [None]:
                node = deepcopy(original)
                if f is None:
                    node["mechanics"]["extra_obligation"] = True
                else:
                    del node["mechanics"][f]
                g.nodes[o] = node
                try:
                    areas.lower(g, k, units)
                except Review:
                    count += 1
                else:
                    raise AssertionError("accepted altered term " + o + str(f))
                finally:
                    g.nodes[o] = original
    return count


def timing(graph, units, keys):
    g = indexed(with_locations(graph))
    options = {}
    for key in keys:
        try:
            options[key] = activation.component(g, key, units)["program"]
        except Review as exc:
            options[key] = str(exc)
    return options


def measure(stage, out):
    p = paths()
    base = gate.load(BASE)
    controls = set(gate.load(HERE / "development.json")["cohort"])
    graph, units, raw = overlay(p, stage)
    write(out.with_suffix(".gold"), raw)
    rows, stops = compile_all(graph, units)
    write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    prior = gate.load(p["earlier"])["rows"]
    require(
        len(stops) == 339
        and len(prior) == 66
        and all(canonical(rows.get(k)) == canonical(v) for k, v in prior.items()),
        "protected programs",
    )
    fresh = set(rows) - prior.keys()
    for k in sorted(controls - fresh):
        print(k, stops[k])
    require(
        len(controls) == 4 and controls <= fresh <= base["stops"].keys(), "development"
    )
    if stage != "transfer":
        require(controls == fresh, "unreviewed addition")
    require(all(not rows[k]["program"]["held"] for k in fresh), "partial")
    neg = check_graph(graph, units, fresh)
    ids, other_graph = common_compile.opaque(graph, sorted(stops))
    other, _ = compile_all(other_graph, units)
    expected = renamed(Slice({k: r["program"] for k, r in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({k: r["program"] for k, r in other.items()}),
        "identity",
    )
    options = timing(graph, units, sorted(stops))
    triggers = {k for k, v in base["stops"].items() if "trigger terms" in v.values()}
    require(len(triggers) == 81, "denominator")
    modes = {
        k: sorted(v["activation"]) if isinstance(v, dict) else v
        for k, v in options.items()
    }
    n = sum(isinstance(modes[k], list) for k in triggers)
    print(
        "timing",
        n,
        [(k, modes[k]) for k in sorted(triggers) if not isinstance(modes[k], list)][:6],
    )
    report = dict(
        graph=digest(raw),
        programs={k: r["sha256"] for k, r in rows.items()},
        new=sorted(fresh),
        controls=sorted(controls),
        modes=modes,
        negative_graph=neg,
        stops={k: stops[k] for k in base["stops"] if k not in fresh},
    )
    metrics = dict(
        roots=len(stops),
        protected=65,
        development=len(controls),
        timing=n,
        negative_graph=neg,
        opaque=len(other),
    )
    if stage != "terms":
        from .behavior import exercise

        p["probe"] = ROOT / "target/debug/composition-probe"
        protected = out.with_suffix(".protected")
        write(
            protected,
            canonical(
                dict(rows={k: rows[k] for k in gate.load(p["original"])["rows"]})
            ),
        )
        parity, counts = common_parity.qualify(dict(p, programs=protected), out)
        cases, _ = previous(p, rows, other, ids, set(base["cases"]), "transfer")
        require(
            digest(canonical(parity)) == base["parity"] and cases == base["cases"],
            "prior traces",
        )
        report["cases"], report["timing_cases"], extra = exercise(
            p, rows, other, ids, options, fresh, stage
        )
        metrics.update(extra, settled=counts["settled"] + len(cases))
        if stage == "transfer":
            dev = gate.load(ROOT / "proof17")
            for field in ("programs", "cases"):
                require(
                    all(report[field].get(k) == v for k, v in dev[field].items()),
                    "freeze",
                )
            require(dev["timing_cases"] == report["timing_cases"], "timing behavior")
            metrics.update(transfers=len(fresh - controls), held=len(report["stops"]))
    return report, metrics


def config(stage, pins):
    if stage == "transfer":
        return {"graph": pins["held-fields.json"]}
    return {"projection": pins["implementation"]}


def main():
    stage = sys.argv[1]
    pins = frozen(stage)

    def construct():
        out = Path(sys.argv[2])
        report, metrics = measure(stage, out)
        require(frozen(stage) == pins, "input drift")
        write(out, canonical(report))
        return metrics

    with gate.experiment(
        FAMILY + "-" + stage,
        HERE / (stage + ".json"),
        ROOT / "proof17" if stage == "transfer" else BASE,
        config(stage, pins),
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
