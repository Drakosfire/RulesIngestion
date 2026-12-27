"""Admission and paired full-graph replay for the post-wall holds."""

import os
import sys
from pathlib import Path
from copy import deepcopy
from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.srd_program import Slice
from .. import study as walls
from .graph import HERE, CONTROL, bind, withdraw, restore, screen, components

gate = walls.gate
FAMILY = "h4-held260"
BASE = walls.Y / "transfer17"
METRICS = (
    "roots restored facts treatments components records opaque cases mutations".split()
)


def pins():
    frozen = walls.pins("transfer")
    require(
        frozen == gate.load(walls.HERE / "transfer.json")["freeze"], "occurrence drift"
    )
    for name, p in {
        "reference": BASE,
        "gold": BASE.with_suffix(".gold"),
        "compiled": BASE.with_suffix(".compiled"),
        "occurrence_receipt": walls.HERE / "receipt.json",
        "proposal": walls.HERE.parent / "held/assertions.psv",
        "proposal_reader": walls.HERE.parent / "held/overlay.py",
        "protocol": Path(os.environ["OM"]) / "Research/preflight/srd-held260.md",
        "experiment": HERE / "study.py",
        "bindings": HERE / "bindings.json",
        "transform": HERE / "graph.py",
    }.items():
        frozen[name] = gate.digest(p)
    require(frozen["reference"] == frozen["occurrence_receipt"], "previous report")
    return frozen


def settings(frozen):
    return dict(
        graph=digest(
            canonical(
                [frozen[k] for k in ("gold", "bindings", "transform", "proposal")]
            )
        )
    )


def compile_pair(g, u, reference, held, changed):
    rows, stops = compile_all(g, u)
    require(
        len(stops) == 339 and stops.keys() == reference["stops"].keys(), "population"
    )
    added = rows.keys() - reference["rows"].keys()
    require(not added, "stop for independent qualification " + str(sorted(added)))
    require(canonical(rows) == canonical(reference["rows"]), "program or proof drift")
    require(
        all(stops[k] == reference["stops"][k] for k in stops.keys() - changed),
        "unrelated refusal",
    )
    ids, alias = opaque(g, sorted(stops))
    other, refusals = compile_all(alias, u)
    mapped = renamed(Slice({k: v["program"] for k, v in rows.items()}, [], {}), ids)
    require(
        canonical(mapped.nodes)
        == canonical({k: v["program"] for k, v in other.items()}),
        "opaque behavior",
    )
    result = {}
    for k in sorted(held):

        def stop(row):
            return {
                name.split(".")[-1]: v
                for name, v in row.items()
                if name.startswith("semantic_lifting.")
            }

        real = stop(stops[k])
        hidden = stop(refusals[ids[k]])
        require(len(real) == 1, "missing decision " + k)
        ((route, why),) = real.items()
        require(
            hidden == {route: why.replace(k, ids[k])} or hidden == real,
            "opaque refusal " + k + str((real, hidden)),
        )
        result[k] = [route, why]
    return result, (rows, ids, other)


def replay(g, u, compiled, held):
    rows, ids, other = compiled
    previous = gate.load(BASE)
    areas = gate.load(walls.BASE)
    fresh = set(areas["new"])
    options = walls.prior.timing(g, u, sorted(ids))
    require(
        {
            k: sorted(v["activation"]) if isinstance(v, dict) else v
            for k, v in options.items()
        }
        == areas["modes"],
        "timing",
    )
    p = dict(probe=walls.PROBE, bundle=walls.BUNDLE)
    old, timing, counts = walls.exercise(
        p, rows, other, ids, options, fresh, "transfer"
    )
    require(
        old == areas["cases"]
        and timing == areas["timing_cases"]
        and counts == previous["prior_cases"],
        "area drift",
    )
    suites = gate.load(walls.HERE / "controls.json") | gate.load(
        walls.HERE / "additional-cases.json"
    )
    cases = counts["relabeled"] + counts["timing_cases"]
    for k, before in previous["new"].items():
        prog = rows[k]["program"]
        after = walls.check(
            p, k, prog, ids[k], other[ids[k]]["program"], walls.cases(prog, suites[k])
        )
        require(after | dict(program=rows[k]["sha256"]) == before, "wall drift")
        cases += after["relabeled"]
    neg = walls.prior.check_graph(g, u, fresh)
    extra = walls.prior.check_graph(g, u, previous["new"])
    require(
        neg == areas["negative_graph"] and extra == previous["negative_graph"],
        "mutation drift",
    )
    return dict(cases=cases, mutations=neg + extra)


def run(out):
    before = gate.load(BASE)
    require(before["roots"] == 339 and before["programs"] == 78, "reference")
    gold = BASE.with_suffix(".gold")
    src = gate.load(gold)["graph"]["sources"]
    ref = gate.load(BASE.with_suffix(".compiled"))
    held = set(gate.load(walls.BASE)["stops"]) - before["new"].keys()
    require(
        len(held) == 260
        and not held & ref["rows"].keys()
        and before["held"].keys() <= held,
        "holds",
    )
    g, u = read_gold(gold.read_bytes(), before["graph"])
    screen_by_root = screen(g, held)
    data = gate.load(HERE / "bindings.json")
    require(len(data) == 6 and data.keys() <= held, "cohort")
    report = dict(screen=screen_by_root, arms={})

    def arm(name, graph, delta, changed):
        overlays = src["overlays"] + ([digest(canonical(delta))] if delta else [])
        raw = project_gold(graph, u, release=src["release"], overlays=overlays)
        if not delta:
            require(digest(raw) == before["graph"], "restore drift")
        reopened, text = read_gold(raw, digest(raw))
        require(text == u and reopened.evidence == g.evidence, "evidence drift")
        reasons, compiled = compile_pair(reopened, text, ref, held, changed)
        report["arms"][name] = dict(graph=digest(raw), stops=reasons)
        print(name, len(reasons), "decisions", flush=True)
        return reopened, compiled

    edits = withdraw(g, held)
    arm("withdraw", g, edits, held)
    restore(g, edits)
    clean, compiled = arm("restored", g, None, set())
    report["prior"] = replay(clean, u, compiled, held)
    flat = deepcopy(clean)
    for suffix, (role, fields) in data[CONTROL].items():
        node = flat.nodes[CONTROL + "_" + suffix]
        if role == "boundary":
            require(not fields.keys() & node["mechanics"].keys(), "duplicate")
            node["mechanics"].update(fields)
        node["semantics"] = dict(
            recipient="area", area_fields=sorted(node["mechanics"])
        )
    arm("single", flat, [CONTROL, data[CONTROL], "single exposure"], {CONTROL})
    records = bind(clean, data)
    reopened, compiled = arm("subscriptions", clean, records, set(data))
    report["components"] = components(reopened)
    require(replay(reopened, u, compiled, held) == report["prior"], "replay")
    report["facts"] = edits
    report["cohort"] = sorted(data)
    walls.write(out, canonical(report))
    return dict(
        roots=len(ref["stops"]),
        restored=len(held),
        facts=len(edits),
        treatments=len(data),
        components=len(report["components"]),
        records=len(ref["rows"]),
        opaque=len(report["arms"]) * 339,
        **report["prior"],
    )


def main():
    frozen = pins()

    def construct():
        result = run(Path(sys.argv[1]))
        require(pins() == frozen, "drift")
        return result

    with gate.experiment(
        FAMILY,
        HERE / "plan.json",
        BASE,
        settings(frozen),
        frozen,
        check=len(sys.argv) == 1,
        construct=construct,
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.digest(sys.argv[1]),
                gate.load(receipt)["measurements"],
            )


if __name__ == "__main__":
    main()
