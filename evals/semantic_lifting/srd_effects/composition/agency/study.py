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
from . import graph

gate = s.gate
OUT = Path(os.environ["ACT"])
PROBE = OUT / "target/debug/composition-probe"
HERE = Path(__file__).parent
BASE = reference.OUT / "convergence17"
ORDER = [
    "communication",
    "communication-transfer",
    "movement",
    "movement-transfer",
    "control",
    "control-transfer",
    "synthesis",
]
FAMILY = "h4-agency-turn-"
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
            Path(os.environ["OM"]) / ("Research/preflight/srd-agency-" + name + ".md")
        )
    for f in sorted(reference.HERE.glob("*.py")):
        frozen["prior-" + f.name] = gate.digest(f)
    prior = reference.parent("convergence")
    for ext in ("", ".gold", ".compiled"):
        frozen["timing" + ext] = gate.digest(prior.with_suffix(ext))
    if "control" in phases(stage):
        frozen["correction"] = gate.digest(
            Path(os.environ["OM"]) / "Research/preflight/srd-agency-turn.md"
        )
        for label in ("control", "control-transfer"):
            frozen["first-" + label] = gate.digest(
                HERE / "initial" / (label + "-receipt.json")
            )
        frozen["enforcement"] = gate.digest(
            Path(os.environ["OM"]) / "Research/preflight/srd-agency-constraints.md"
        )
    frozen["cases"] = gate.digest(HERE / "cases.py")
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
    return stage.endswith("-transfer") or stage == "synthesis"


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
    facts = {}
    for phase in phases(stage):
        mod = importlib.import_module("." + phase, __package__)
        suites.update(mod.controls() | mod.candidates())
        facts.update(gate.load(HERE / (phase + ".json")))
    targets = unresolved if transfer(stage) else set(mod.controls())
    require(targets <= unresolved, "wrong population")
    for key in sorted(targets):
        graph.bind(g, key, facts, phases(stage), stage == "synthesis")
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
        {k for k in stops if now[k] != before[k]} == set(gate.load(BASE)["new"]),
        "timing drift",
    )
    for k in gate.load(BASE)["new"]:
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
    if stage == "synthesis":
        for k, examples in mod.combined().items():
            proofs_check = qualify(p, rows, other, ids, k, examples)
            cross[k] = proofs_check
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
        cross=cross,
        mutations=mutations,
        new=sorted(delta),
        held=held,
        attempted=len(targets),
    )
    if stage in {"control", "control-transfer"}:
        from scripts.common_replay import batch
        from copy import deepcopy

        first = gate.load(HERE / "initial" / (stage + "-receipt.json"))
        key = "spell_command"
        proof = first["qualified"][key]
        changed = deepcopy(result)
        changed["qualified"][key]["trace"] = proof["trace"]
        require(changed == first, "unexpected change beyond the corrected trace")
        spec = rows[key]["program"]
        questions = [s.request(key, c, spec["level"]) for c in suites[key]]
        answers = batch(p, {key: spec}, cases=questions)
        require(digest(canonical(answers)) == proofs[key]["trace"], "non-repeatable")
        # Reverse precisely the stale pending status of the first recipient.
        mixed = answers[5]["result"]
        field = mixed["sources"]["z"]
        require(
            not mixed["active"]
            and not field["active"]
            and not field["effective"]
            and field["state"]["subjects"] == {},
            "stale command",
        )
        field["active"] = field["effective"] = mixed["active"] = True
        field["state"]["subjects"] = mixed["initial"]["subjects"]
        require(
            digest(canonical(answers)) == proof["trace"], "unrelated behavior change"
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
