"""Two registered arms. The second may add only one Gold proposal."""

from pathlib import Path
import os
import sys
from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from semantic_lifting import areas
from semantic_lifting.candidates import indexed
from semantic_lifting.common_program import compile_all
from semantic_lifting.common_terms import with_locations
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import require, canonical, digest, Review
from semantic_lifting.srd_program import Slice
from ..area_composition.transfer import study as prev
from .graph import qualify
from .cases import suite

gate = prev.gate
old = prev.prior.old
HERE = Path(__file__).resolve().parent
OUTPUT = Path(os.environ["I"])
U = Path(os.environ["U"])
PROBE = OUTPUT / "target/debug/composition-probe"
BASE = prev.BASE
FAMILY = "h4-source-motion-"
METRICS = "roots protected opaque accepted refused cases mutations".split()


def pins(stage):
    frozen = prev.prior.pins("control")
    baseline = gate.load(prev.HERE / "motion-plan.json")["freeze"]
    for k, v in frozen.items():
        if k not in ("compiler", "engine"):
            require(v == baseline[k], "drift " + k)
    for name, path in dict(
        area_report=BASE,
        area_gold=BASE.with_suffix(".gold"),
        area_programs=BASE.with_suffix(".compiled"),
        graph_edit=prev.HERE / "graph.py",
        suite=prev.HERE / "cases.json",
        study=prev.HERE / "study.py",
        trial=U / "trial17",
        motion=prev.HERE / "motion.py",
    ).items():
        frozen[name] = gate.digest(path)
        require(frozen[name] == baseline[name], name)
    for name, path in dict(
        motion_baseline=U / "motion17",
        projection=HERE / "graph.py",
        evaluator=HERE / "study.py",
        cloud_cases=HERE / "cases.py",
        expectations=HERE / "observations.json",
        cloud_control=HERE / "control.json",
        cloud_binary=PROBE,
        cloud_goal=Path(os.environ["OM"]) / "Research/preflight/srd-source-motion.md",
    ).items():
        frozen[name] = gate.digest(path)
    require(
        frozen["motion_baseline"]
        == "0dcba7d88b51bbdca1888ad0a7b796d8ad9498e9f2cc6a8a1db124e8df9692d2",
        "motion baseline",
    )
    if stage == "transfer":
        require(
            frozen == gate.load(HERE / "control-plan.json")["freeze"], "consumer drift"
        )
        frozen["proposal"] = gate.digest(HERE / "transfer.json")
        for ext in ("", ".gold", ".compiled"):
            pin = gate.digest(OUTPUT / ("control17" + ext))
            require(
                pin == gate.digest(OUTPUT / ("control71" + ext)), "control mismatch"
            )
            frozen["control17" + ext] = pin
    return frozen


def settings(stage, frozen):
    if stage == "transfer":
        return {"graph": frozen["proposal"]}
    return {
        "implementation": digest(
            canonical(
                [
                    frozen[k]
                    for k in ("compiler", "engine", "projection", "cloud_control")
                ]
            )
        )
    }


def verify_links(g, u, key):
    n = 0
    owners = g.links(key, "has_rule")
    for edge in g.edges:
        if edge["subject"] in owners and edge.get("role") in {
            "motion_provider",
            "range_policy",
            "crossing_source",
            "distribution",
            "resolution",
            "amount",
            "success_policy",
            "scaling",
        }:
            bad = Slice(g.nodes, [e for e in g.edges if e is not edge], g.evidence)
            try:
                areas.lower(indexed(with_locations(bad)), key, u)
            except Review:
                n += 1
            else:
                raise AssertionError("accepted missing link " + str(edge))
    require(n >= 7, "mutation coverage")
    return n


def run(stage, out):
    transfer = stage == "transfer"
    base = OUTPUT / "control17" if transfer else BASE
    ref = gate.load(base.with_suffix(".compiled"))
    src = gate.load(base.with_suffix(".gold"))["graph"]["sources"]
    parent = gate.load(base)
    g, u = read_gold(base.with_suffix(".gold").read_bytes(), parent["graph"])
    proposal = gate.load(HERE / (stage + ".json"))
    key = proposal["root"]
    qualify(g, proposal)
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical(proposal))],
    )
    reopened, text = read_gold(raw, digest(raw))
    require(text == u and reopened.evidence == g.evidence, "evidence")
    g = reopened
    rows, stops = compile_all(g, u)
    require(stops.keys() == ref["stops"].keys() and len(stops) == 339, "population")
    require(key in rows, "held " + str(stops[key]))
    require(
        rows.keys() == ref["rows"].keys() | {key} and len(rows) == 80 + int(transfer),
        "unexpected delta",
    )
    require(
        all(stops[k] == ref["stops"][k] for k in stops if k != key), "changed refusal"
    )
    for k, before in ref["rows"].items():
        require(canonical(before) == canonical(rows[k]), "program or provenance " + k)
    ids, alias = opaque(g, sorted(stops))
    other, _ = compile_all(alias, u)
    expected = renamed(Slice({k: v["program"] for k, v in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({k: v["program"] for k, v in other.items()}),
        "opaque drift",
    )
    p = dict(probe=PROBE, bundle=old.BUNDLE)
    earlier = prev.regress(g, u, rows, ids, other, p)
    new = {}
    oracle = gate.load(HERE / "observations.json")
    original = gate.load(prev.HERE / "cases.json")
    for k in sorted(oracle.keys() & rows.keys()):
        facts = oracle[k]
        prog = rows[k]["program"]
        require(
            not prog["held"]
            and prog["feet"] == facts["range"]
            and prog["level"] == facts["slot"]
            and prog["duration"] == dict(concentration=True, rounds=facts["rounds"]),
            "cast terms",
        )
        tests = old.cases(prog, suite(facts, original[k]))
        receipt = old.check(p, k, prog, ids[k], other[ids[k]]["program"], tests)
        require(receipt["accepted"] >= 19 and receipt["refused"] >= 35, "behavior")
        new[k] = receipt | dict(program=rows[k]["sha256"])
    require(key in new and len(new) == 1 + int(transfer), "cohort")
    if transfer:
        require(all(new[k] == v for k, v in parent["new"].items()), "changed control")
    mutations = old.prior.check_graph(g, u, new) + sum(
        verify_links(g, u, k) for k in new
    )
    result = dict(
        graph=digest(raw),
        roots=len(stops),
        records=len(rows),
        prior=earlier,
        new=new,
        mutations=mutations,
    )
    old.write(out.with_suffix(".gold"), raw)
    old.write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    old.write(out, canonical(result))
    return dict(
        roots=len(stops),
        protected=len(ref["rows"]),
        opaque=len(other),
        cases=earlier["cases"],
        mutations=mutations,
        accepted=new[key]["accepted"],
        refused=new[key]["refused"],
        transfer=int(transfer),
    )


def main():
    stage = sys.argv[1]
    require(stage in ("control", "transfer"), "stage")
    frozen = pins(stage)

    def construct():
        result = run(stage, Path(sys.argv[2]))
        require(frozen == pins(stage), "drift")
        return result

    with gate.experiment(
        FAMILY + stage,
        HERE / (stage + "-plan.json"),
        BASE if stage == "control" else OUTPUT / "control17",
        settings(stage, frozen),
        frozen,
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
