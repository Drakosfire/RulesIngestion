"""Paired common-program replay. Candidate identifiers never enter the compiler."""

from pathlib import Path
import os
import sys
import re
import csv
from copy import deepcopy
from scripts.common_compile import opaque
from scripts.common_replay import batch
from scripts.lifecycle_build import renamed
from semantic_lifting.candidates import indexed
from semantic_lifting.common_program import compile_all
from semantic_lifting.common_terms import with_locations
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice
from semantic_lifting import subscriptions
from ..clouds import study as clouds
from ..areas.behavior import request, read
from . import graph, hit, grant, light

gate = clouds.gate
old = clouds.old
HERE = Path(__file__).resolve().parent
OUT = Path(os.environ["R"])
PROBE = OUT / "target/debug/composition-probe"
BASE = clouds.OUTPUT / "transfer17"
FAMILY = "h4-linked-v2-"
METRICS = (
    "roots records protected opaque prior mutations settled refused attempted".split()
)
ORDER = [
    "hit",
    "hit-transfer",
    "grant",
    "grant-transfer",
    "light",
    "light-transfer",
    "light-convergence-transfer",
]
MODULES = {"hit": hit, "grant": grant, "light": light}
PATTERNS = {
    "light": r"\b(?:light|darkness|illuminat\w*|dim|bright|sunlight|darkvision|invisible|invisibility|obscur\w*|glow\w*|visibility|emission)\b",
    "grant": r"\b(?:action|bonus action|repeat(?:ed|able)?|reactivate|command|later turn|subsequent turn|each of your turns|reposition|transfer|retarget|on your turn|you can move|can use)\b",
    "hit": r"\b(?:hits?|hitting|on a miss|attack rolls?|attacks? with|weapon attacks?|melee attacks?|attacker)\b(?! [Pp]oints?)",
}


def cohort(g, u, phase, rows):
    # Cast a wide net including defenders, attack restrictions and ambiguous contexts.
    with (HERE.parents[1] / "catalog.csv").open() as f:
        catalog = {r["id"]: r for r in csv.DictReader(f) if r["kind"] == "spell"}
    require(len(catalog) == 339, "population")
    found = set()
    for k, r in catalog.items():
        if k in rows or r["status"] == "partial":
            continue
        text = " ".join(
            u.get(t, "")
            for o in sorted({k} | g.links(k, "has_rule"))
            for t in sorted(g.links(o, "supported_by"))
        )
        # Ignore the spell header itself when screening body action grants.
        if phase == "grant":
            text = " ".join(
                t
                for o in sorted({k} | g.links(k, "has_rule"))
                for j in sorted(g.links(o, "supported_by"))
                if (t := u.get(j, ""))
                and not (t.startswith("Casting Time:") and len(t) < 160)
            )
        if re.search(PATTERNS[phase], text + " " + r["prior_obligation"], re.I):
            found.add(k)
    return found


def parent(stage):
    i = ORDER.index(stage)
    return OUT / (ORDER[i - 1] + "17") if i else BASE


def pins(stage):
    x = clouds.pins("control")
    baseline = gate.load(clouds.HERE / "control-plan.json")["freeze"]
    require(
        all(x[k] == v for k, v in baseline.items() if k not in {"compiler", "engine"}),
        "baseline drift",
    )
    base = parent(stage)
    for ext in ("", ".gold", ".compiled"):
        f = base.with_suffix(ext)
        x["base" + ext] = gate.digest(f)
        require(
            gate.digest(base.with_name(base.name[:-2] + "71").with_suffix(ext))
            == x["base" + ext],
            "unpaired reference",
        )
    x.update(
        probe=gate.digest(PROBE),
        protocol=gate.digest(
            Path(os.environ["OM"]) / "Research/preflight/srd-linked-effects.md"
        ),
    )
    with (HERE.parents[1] / "catalog.csv").open() as f:
        x["population"] = digest(
            canonical(
                [
                    (r["id"], r["prior_obligation"], r["status"] == "partial")
                    for r in csv.DictReader(f)
                    if r["kind"] == "spell"
                ]
            )
        )
    x["grant_facts"] = gate.digest(HERE / "grant-facts.json")
    x["grant_protocol"] = gate.digest(
        Path(os.environ["OM"]) / "Research/preflight/srd-linked-grant.md"
    )
    x["light_facts"] = gate.digest(HERE / "light-facts.json")
    x["light_protocol"] = gate.digest(
        Path(os.environ["OM"]) / "Research/preflight/srd-linked-light.md"
    )
    for f in sorted(HERE.glob("*.py")):
        x["linked_" + f.name] = gate.digest(f)
    if stage.endswith("-transfer"):
        before = gate.load(HERE / (stage.split("-")[0] + "-plan.json"))["freeze"]
        require(
            {k: v for k, v in x.items() if not k.startswith("base")}
            == {k: v for k, v in before.items() if not k.startswith("base")},
            "consumer drift",
        )
    return x


def settings(stage, x):
    name = "graph" if stage.endswith("-transfer") else "implementation"
    return {name: digest(canonical([stage, x]))}


def regress(g, u, rows, ids, other, p):
    earlier = clouds.prev.regress(g, u, rows, ids, other, p)
    oracle = gate.load(clouds.HERE / "observations.json")
    prior = gate.load(clouds.prev.HERE / "cases.json")
    ref = gate.load(BASE)
    for k, facts in oracle.items():
        prog = rows[k]["program"]
        cases = old.cases(prog, clouds.suite(facts, prior[k]))
        got = old.check(p, k, prog, ids[k], other[ids[k]]["program"], cases)
        require(
            got | dict(program=rows[k]["sha256"]) == ref["new"][k], "cloud regression"
        )
    n = old.prior.check_graph(g, u, oracle) + sum(
        clouds.verify_links(g, u, k) for k in oracle
    )
    require(n == 57 and earlier == ref["prior"], "baseline regression")
    return dict(cases=313, mutations=278)


def behavior(p, k, row, ids, other, cases):
    spec = row["program"]
    qs = [request(k, c, spec["level"]) for c in cases]
    for q, case in zip(qs, cases, strict=True):
        if "modifier" in case:
            q["grant"]["casting_modifier"] = case["modifier"]
    for q in qs:
        for event in q["events"]:
            if event.get("action") == "$self":
                event["action"] = k
    answers = batch(p, {k: spec}, cases=qs)
    a = ids[k]
    alt = batch(
        p,
        {a: other[a]["program"]},
        cases=renamed(Slice({"requests": qs}, [], {}), {k: a}).nodes["requests"],
    )
    require(canonical(answers) == canonical(alt), "identity routing")
    settled = 0
    for i, (c, result) in enumerate(zip(cases, answers, strict=True)):
        label = f"{k} case {i}"
        if "expect" not in c:
            require(result == {"status": "hold"}, label + " expected atomic hold")
            continue
        require(result["status"] == "settled", label + " held")
        settled += 1
        payment = result["payment"]
        require(
            payment["spent"] == spec["price"]
            and (
                not spec["price"]
                or (payment["remaining"] == 1 and payment["slot"] == qs[i]["slot"])
            ),
            label + " payment",
        )
        for field, expected in c["expect"].items():
            got = read(result, field)
            require(
                canonical(got) == canonical(expected),
                f"{label} {field} {got!r} != {expected!r}",
            )
    require(settled >= 3 and len(cases) - settled >= 5, "case coverage")
    return dict(
        accepted=settled,
        refused=len(cases) - settled,
        relabeled=len(cases),
        trace=digest(canonical(answers)),
        program=row["sha256"],
    )


def mutate(g, u, k):
    view = indexed(with_locations(g))
    n = 0
    for o in sorted(view.links(k, "has_rule")):
        node = view.nodes[o]
        for field in [None, *node["mechanics"]]:
            bad = deepcopy(node)
            if field:
                del bad["mechanics"][field]
            else:
                bad["mechanics"]["unclaimed"] = True
            view.nodes[o] = bad
            try:
                subscriptions.lower(view, k, u)
            except Review:
                n += 1
            else:
                raise AssertionError("lost obligation " + str(field))
            finally:
                view.nodes[o] = node
    return n


def run(stage, out):
    phase = stage.split("-")[0]
    transfer = stage.endswith("-transfer")
    base = parent(stage)
    src = gate.load(base.with_suffix(".gold"))["graph"]["sources"]
    ref = gate.load(base.with_suffix(".compiled"))
    previous = gate.load(base)
    g, u = read_gold(base.with_suffix(".gold").read_bytes(), previous["graph"])
    controls = MODULES[phase].controls()
    targets = cohort(g, u, phase, ref["rows"]) if transfer else set(controls)
    final = stage == "light-convergence-transfer"
    if final:
        # Reopen every unresolved owner, including any broad-screen misses.
        targets = ref["stops"].keys() - ref["rows"].keys() - {"spell_hideous_laughter"}
        require(len(targets) == 338 - len(ref["rows"]), "final coverage")
    elif transfer:
        require(MODULES[phase].candidates().keys() <= targets, "missing candidate")
    treatment = "combined" if final else phase
    facts = gate.load(HERE / (phase + "-facts.json")) if phase != "hit" else {}
    for k in sorted(targets):
        rule_ids = g.links(k, "has_rule")
        pending = {
            o: v
            for o, v in facts.items()
            if o in rule_ids and not v.keys() <= g.nodes[o].get("mechanics", {}).keys()
        }
        graph.bind(g, k, treatment, pending)
    proposal = dict(domain=treatment, owners=sorted(targets))
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical(proposal))],
    )
    reopened, text = read_gold(raw, digest(raw))
    require(text == u and reopened.evidence == g.evidence, "lost evidence")
    g = reopened
    rows, stops = compile_all(g, u)
    require(stops.keys() == ref["stops"].keys() and len(stops) == 339, "population")
    delta = rows.keys() - ref["rows"].keys()
    require(
        delta <= targets and (transfer or delta == targets),
        "unexpected delta " + str({k: stops[k] for k in sorted(targets - delta)[:3]}),
    )
    for k, v in ref["rows"].items():
        require(k in rows and canonical(rows[k]) == canonical(v), "changed proof " + k)
    require(
        all(v == ref["stops"][k] for k, v in stops.items() if k not in targets),
        "other refusal",
    )
    ids, alias = opaque(g, sorted(stops))
    other, _ = compile_all(alias, u)
    expected = renamed(Slice({k: v["program"] for k, v in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({k: v["program"] for k, v in other.items()}),
        "opaque drift",
    )
    p = dict(probe=PROBE, bundle=old.BUNDLE)
    prior = regress(g, u, rows, ids, other, p)
    cumulative = previous.get("qualified", {})
    suites = {}
    for module in MODULES.values():
        suites.update(module.controls() | module.candidates())
    proofs = {}
    mutations = 0
    for k in sorted(delta | cumulative.keys()):
        require(not rows[k]["program"]["held"] and k in suites, "missing oracle " + k)
        proofs[k] = behavior(p, k, rows[k], ids, other, suites[k])
        if k in cumulative:
            require(proofs[k] == cumulative[k], "changed observation " + k)
        mutations += mutate(g, u, k)
    blocked = {}
    for k in sorted(targets - delta):
        blocked[k] = stops[k].get(subscriptions.__name__, "no independent event owner")
    result = dict(
        graph=digest(raw),
        roots=len(stops),
        records=len(rows),
        prior=prior,
        qualified=proofs,
        new=sorted(delta),
        mutations=mutations,
        held=blocked,
    )
    old.write(out.with_suffix(".gold"), raw)
    old.write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    old.write(out, canonical(result))
    return dict(
        roots=len(stops),
        records=len(rows),
        opaque=len(other),
        prior=prior["cases"],
        protected=len(ref["rows"]),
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
        answer = run(stage, Path(sys.argv[2]))
        require(f == pins(stage), "drift")
        return answer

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
