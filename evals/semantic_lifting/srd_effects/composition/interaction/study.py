"""Private execution with the previous 339-root proof as the exact reference."""

import os
import sys
import csv
import importlib
from pathlib import Path
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.srd_program import Slice
from semantic_lifting import subscriptions
from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from scripts.common_replay import batch
from ..linked import study as s
from . import graph

gate = s.gate
OUT = Path(os.environ["WARD"])
PROBE = OUT / "target/debug/composition-probe"
HERE = Path(__file__).parent
BASE = s.OUT / "growth17"
ORDER = [
    "wards",
    "wards-transfer",
    "detection",
    "detection-transfer",
    "illusions",
    "illusions-transfer",
    "convergence",
]
FAMILY = "h4-interaction-anchors-"
METRICS = s.METRICS + ["gained"]


def parent(stage):
    i = ORDER.index(stage)
    return OUT / (ORDER[i - 1] + "17") if i else BASE


def pins(stage):
    frozen = s.pins("hit")
    for k, v in gate.load(s.HERE / "growth-plan.json")["freeze"].items():
        if k in frozen and k not in ("compiler", "engine") and not k.startswith("base"):
            require(v == frozen[k], "changed harness " + k)
    for ext in ("", ".gold", ".compiled"):
        p = parent(stage)
        frozen["base" + ext] = gate.digest(p.with_suffix(ext))
        require(
            gate.digest(p.with_name(p.name[:-2] + "71").with_suffix(ext))
            == frozen["base" + ext],
            "unpaired baseline",
        )
    frozen.update(
        executable=gate.digest(PROBE),
        runner=gate.digest(Path(__file__)),
        edit=gate.digest(HERE / "graph.py"),
    )
    for name in phases(stage):
        frozen[name] = gate.digest(HERE / (name + ".json"))
        frozen[name + "-suite"] = gate.digest(HERE / (name + ".py"))
        frozen[name + "-decision"] = gate.digest(
            Path(os.environ["OM"])
            / ("Research/preflight/srd-interaction-" + name + ".md")
        )
    if "illusions" in phases(stage):
        frozen["clarification"] = gate.digest(
            Path(os.environ["OM"])
            / "Research/preflight/srd-interaction-continuation.md"
        )
        first = gate.load(Path(os.environ["OM"]) / "Research/preflight/catalog.json")[
            "h4-interaction-illusions"
        ]["freeze"]
        require(
            all(
                first[k] == frozen[k]
                for k in (
                    "compiler",
                    "engine",
                    "executable",
                    "illusions",
                    "illusions-suite",
                    "detection",
                    "detection-suite",
                    "wards",
                    "wards-suite",
                )
            ),
            "prior consumers changed",
        )
        frozen["bindings"] = gate.digest(HERE / "bindings.json")
        for record in gate.load(HERE / "bindings.json")["bindings"]:
            stem = f"SRD_CC_v5.2.1_p{record['page'] - 1}"
            for file in (stem + ".png", "stageB.evidence_units.json"):
                frozen[stem + file] = gate.digest(
                    Path(os.environ["PAGES"]) / stem / file
                )
    if transfer(stage):
        current = phases(stage)[-1]
        before = gate.load(HERE / (current + "-plan.json"))["freeze"]
        require(
            {k: v for k, v in frozen.items() if not k.startswith("base")}
            == {k: v for k, v in before.items() if not k.startswith("base")},
            "frozen consumers changed",
        )
    return frozen


def phases(stage):
    return [name for name in ORDER[: ORDER.index(stage) + 1] if not transfer(name)]


def transfer(stage):
    return stage.endswith("-transfer") or stage == "convergence"


def settings(stage, f):
    return {
        ("graph" if transfer(stage) else "implementation"): digest(
            canonical([stage, f])
        )
    }


def qualify(p, rows, other, ids, key, cases):
    spec = rows[key]["program"]
    requests = [s.request(key, c, spec["level"]) for c in cases]
    required = {key} | {x["action"] for q in requests for x in q.get("sources", [])}
    answers = batch(p, {k: rows[k]["program"] for k in required}, cases=requests)
    alt = batch(
        p,
        {ids[k]: other[ids[k]]["program"] for k in required},
        cases=renamed(Slice(dict(q=requests), [], {}), ids).nodes["q"],
    )
    require(canonical(answers) == canonical(alt), "opaque result")
    accepted = 0
    for i, (case, result) in enumerate(zip(cases, answers, strict=True)):
        tag = f"{key} case {i}"
        if "expect" not in case:
            require(result == dict(status="hold"), tag + " expected atomic hold")
            continue
        require(result["status"] == "settled", tag + " " + result["status"])
        price = 0 if case.get("mode") == "ritual" else spec["price"]
        require(
            result["payment"]["spent"] == price
            and (
                not price
                or (
                    result["payment"]["remaining"] == 1
                    and result["payment"]["slot"] == requests[i]["slot"]
                )
            ),
            tag + " payment",
        )
        for path, want in case["expect"].items():
            got = s.read(result, path)
            require(
                canonical(got) == canonical(want), tag + f" {path} {got!r} != {want!r}"
            )
        accepted += 1
    require(accepted >= 3 and len(cases) - accepted >= 5, "insufficient cases")
    return dict(
        accepted=accepted,
        refused=len(cases) - accepted,
        relabeled=len(cases),
        trace=digest(canonical(answers)),
        program=rows[key]["sha256"],
    )


def run(stage, out):
    base = parent(stage)
    previous = gate.load(base)
    ref = gate.load(base.with_suffix(".compiled"))
    src = gate.load(base.with_suffix(".gold"))["graph"]["sources"]
    g, u = read_gold(base.with_suffix(".gold").read_bytes(), previous["graph"])
    with (HERE.parents[1] / "catalog.csv").open() as f:
        catalog = {r["id"]: r for r in csv.DictReader(f) if r["kind"] == "spell"}
    unresolved = (
        catalog.keys()
        - ref["rows"].keys()
        - {k for k, r in catalog.items() if r["status"] == "partial"}
    )
    require(
        len(catalog) == 339 and unresolved == previous["held"].keys(), "held baseline"
    )
    suites = {}
    for phase in phases(stage):
        mod = importlib.import_module("." + phase, __package__)
        suites.update(mod.controls() | mod.candidates())
    targets = unresolved if transfer(stage) else set(mod.controls())
    require(targets <= unresolved, "wrong population")
    facts = gate.load(HERE / (phases(stage)[-1] + ".json"))
    for key in sorted(targets):
        graph.bind(g, key, facts, "convergence" if stage == "convergence" else phase)
    if stage == "convergence":
        repaired = graph.bind_header(
            g, u, Path(os.environ["PAGES"]), gate.load(HERE / "bindings.json")
        )
        require(repaired in targets, "evidence outside cohort")
        suites.update(mod.convergence())
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical([stage, facts, sorted(targets)]))],
    )
    reopened, text = read_gold(raw, digest(raw))
    require(text == u and reopened.evidence == g.evidence, "source drift")
    g = reopened
    rows, stops = compile_all(g, u)
    delta = rows.keys() - ref["rows"].keys()
    require(
        stops.keys() == catalog.keys() and delta <= targets,
        "unexpected projection " + str(sorted(delta - targets)),
    )
    require(
        transfer(stage) or delta == targets,
        "missing controls " + str({k: stops[k] for k in targets - delta})[:650],
    )
    require(
        all(canonical(rows.get(k)) == canonical(v) for k, v in ref["rows"].items()),
        "changed proof",
    )
    require(
        all(stops[k] == ref["stops"][k] for k in catalog.keys() - targets),
        "unrelated decision "
        + str(
            sorted(k for k in catalog.keys() - targets if stops[k] != ref["stops"][k])[
                :6
            ]
        ),
    )
    ids, alias = opaque(g, sorted(stops))
    other, _ = compile_all(alias, u)
    expected = renamed(Slice({k: v["program"] for k, v in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({k: v["program"] for k, v in other.items()}),
        "opaque programs",
    )
    p = dict(probe=PROBE, bundle=s.old.BUNDLE)
    if stage == "convergence":
        # The pre-area timing oracle includes negative evidence for every
        # held header. Replay that exact graph with today's rows and probe.
        from ..areas.study import timing

        original, units = read_gold(
            base.with_suffix(".gold").read_bytes(), previous["graph"]
        )
        prior = s.regress(original, units, rows, ids, other, p)
        before = timing(original, units, sorted(stops))
        now = timing(g, u, sorted(stops))
        require(
            {k for k in stops if now[k] != before[k]} == {repaired}
            and isinstance(before[repaired], str)
            and isinstance(now[repaired], dict)
            and repaired in delta
            and now[repaired]["activation"] == rows[repaired]["program"]["activation"],
            "unexpected timing revision " + str(stops[repaired])[:520],
        )
    else:
        prior = s.regress(g, u, rows, ids, other, p)
    earlier = {}
    for m in s.MODULES.values():
        earlier.update(m.controls() | m.candidates())
    proofs = {}
    mutations = 0
    for k in sorted(delta | previous["qualified"].keys()):
        require(not rows[k]["program"]["held"], "partial")
        if k in earlier:
            proofs[k] = s.behavior(p, k, rows[k], ids, other, earlier[k])
        else:
            proofs[k] = qualify(p, rows, other, ids, k, suites[k])
        if k not in delta:
            require(proofs[k] == previous["qualified"][k], "prior behavior " + k)
        mutations += s.mutate(g, u, k)
    held = {
        k: stops[k].get(subscriptions.__name__, "no independent interaction owner")
        for k in sorted(unresolved - delta)
    }
    result = dict(
        roots=339,
        records=len(rows),
        graph=digest(raw),
        prior=prior,
        qualified=proofs,
        mutations=mutations,
        new=sorted(delta),
        held=held,
        attempted=len(targets),
    )
    s.old.write(out.with_suffix(".gold"), raw)
    s.old.write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    s.old.write(out, canonical(result))
    return dict(
        roots=339,
        records=len(rows),
        protected=len(ref["rows"]),
        opaque=len(other),
        prior=prior["cases"],
        mutations=mutations,
        settled=sum(v["accepted"] for v in proofs.values()),
        refused=sum(v["refused"] for v in proofs.values()),
        attempted=len(targets),
        gained=len(delta),
    )


def main():
    stage = sys.argv[1]
    f = pins(stage)

    def construct():
        result = run(stage, Path(sys.argv[2]))
        require(f == pins(stage), "input drift")
        return result

    with gate.experiment(
        FAMILY + stage,
        HERE / (stage + "-plan.json"),
        parent(stage),
        settings(stage, f),
        f,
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
