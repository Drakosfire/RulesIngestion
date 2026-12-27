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
from ..interaction import study as reference
from ..interaction.study import qualify
from ..linked import study as s
from ..agency import graph, study as prior_run

gate = s.gate
OUT = Path(os.environ["OUT"])
PROBE = OUT / "target/debug/composition-probe"
HERE = Path(__file__).parent
BASE = prior_run.OUT / "synthesis17"
ORDER = [
    "predicates",
    "predicates-transfer",
    "entities",
    "entities-transfer",
    "enclosures",
    "enclosures-transfer",
    "integration",
]
FAMILY = "h4-context-ward-"
METRICS = s.METRICS


def parent(stage):
    i = ORDER.index(stage)
    return OUT / (ORDER[i - 1] + "17") if i else BASE


def pins(stage):
    frozen = prior_run.pins("control")
    for k, v in gate.load(prior_run.HERE / "control-plan.json")["freeze"].items():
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
    for f in sorted(prior_run.HERE.glob("*.py")):
        frozen["agency-" + f.name] = gate.digest(f)
    frozen.update(
        executable=gate.digest(PROBE),
        runner=gate.digest(Path(__file__)),
        edit=gate.digest(prior_run.HERE / "graph.py"),
    )
    for name in phases(stage):
        frozen[name] = gate.digest(HERE / (name + ".json"))
        frozen[name + "-suite"] = gate.digest(HERE / (name + ".py"))
        frozen[name + "-decision"] = gate.digest(
            Path(os.environ["OM"]) / ("Research/preflight/srd-context-" + name + ".md")
        )
    for f in sorted(reference.HERE.glob("*.py")):
        frozen["prior-" + f.name] = gate.digest(f)
    prior = reference.parent("convergence")
    for ext in ("", ".gold", ".compiled"):
        frozen["timing" + ext] = gate.digest(prior.with_suffix(ext))
    if "entities" in phases(stage):
        from . import physical

        frozen.update(physical.pins(gate))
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
    return stage.endswith("-transfer") or stage == "integration"


def settings(stage, f):
    return {
        ("graph" if transfer(stage) else "implementation"): digest(
            canonical([stage, f])
        )
    }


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
    for module in [
        importlib.import_module("..interaction." + n, __package__)
        for n in ("wards", "detection", "illusions")
    ]:
        suites.update(module.controls() | module.candidates())
    suites.update(module.convergence())
    for name in prior_run.phases("synthesis"):
        previous_module = importlib.import_module("..agency." + name, __package__)
        suites.update(previous_module.controls() | previous_module.candidates())
    prior_cross = previous_module.combined()
    facts = {}
    for phase in phases(stage):
        mod = importlib.import_module("." + phase, __package__)
        suites.update(mod.controls() | mod.candidates())
        facts.update(gate.load(HERE / (phase + ".json")))
    templates = facts.pop("templates", {})
    if stage == "entities":
        from . import physical

        physical.bind(g, u, templates)
    targets = unresolved if transfer(stage) else set(mod.controls())
    require(targets <= unresolved, "wrong population")
    for key in sorted(targets):
        if stage == "integration":
            mod.normalize(g, key)
        graph.bind(g, key, facts, prior_run.phases("synthesis") + phases(stage), True)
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
    # The timing suite predates the sole verified two-page repair.
    from ..areas.study import timing

    pre = reference.parent("convergence")
    original, units = read_gold(
        pre.with_suffix(".gold").read_bytes(), gate.load(pre)["graph"]
    )
    prior = s.regress(original, units, rows, ids, other, p)
    before = timing(original, units, sorted(stops))
    now = timing(g, u, sorted(stops))
    require(
        {k for k in stops if now[k] != before[k]}
        == set(gate.load(prior_run.BASE)["new"]),
        "timing drift",
    )
    for k in gate.load(prior_run.BASE)["new"]:
        require(
            now[k]["activation"] == rows[k]["program"]["activation"], "activation drift"
        )
    earlier = {}
    for m in s.MODULES.values():
        earlier.update(m.controls() | m.candidates())
    proofs = {}
    cross = {}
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
    for k, examples in prior_cross.items():
        cross[k] = qualify(p, rows, other, ids, k, examples)
    require(cross == previous["cross"], "combination regression")
    combined = {}
    if stage == "integration":
        for k, examples in mod.combined().items():
            proofs_check = qualify(p, rows, other, ids, k, examples)
            combined[k] = proofs_check
    held = {
        k: stops[k].get(subscriptions.__name__, "no independent interaction owner")
        for k in sorted(unresolved - delta)
    }
    from .entities import renewal

    renewed = renewal(p, rows, other, ids) if "entities" in phases(stage) else None
    if "renewed" in previous:
        require(renewed == previous["renewed"], "renewal drift")
    result = dict(
        roots=339,
        records=len(rows),
        graph=digest(raw),
        prior=prior,
        qualified=proofs,
        cross=cross,
        combined=combined,
        renewed=renewed,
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
        interactions=sum(x["relabeled"] for x in combined.values()),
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
