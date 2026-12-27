"""Compare reopened Gold variants under the exact area transfer consumers."""

from pathlib import Path
import os
import sys

from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from semantic_lifting import areas, exposures
from semantic_lifting.candidates import indexed
from semantic_lifting.common_program import compile_all
from semantic_lifting.common_terms import with_locations
from semantic_lifting.damage import Damage
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice
from .. import study as prior
from .graph import CLOUDS, HERE, MOON, intervention

gate = prior.gate
BASE = prior.Q / "transfer17"
HISTORY = Path(os.environ["J"]) / "trial17"
BINDINGS = prior.old.HERE / "transfer/bindings.json"
FAMILY = "h4-held259"
METRICS = "roots decisions detailed records opaque cases mutations components stationary accepted refused".split()


def pins():
    frozen = prior.pins("transfer")
    require(
        frozen == gate.load(prior.HERE / "transfer-plan.json")["freeze"],
        "frozen area comparison",
    )
    for name, path in dict(
        area_report=BASE,
        area_gold=BASE.with_suffix(".gold"),
        area_programs=BASE.with_suffix(".compiled"),
        history=HISTORY,
        bindings=BINDINGS,
        graph_edit=HERE / "graph.py",
        suite=HERE / "cases.json",
        study=HERE / "study.py",
        goal=Path(os.environ["OM"]) / "Research/preflight/srd-held259.md",
    ).items():
        frozen[name] = gate.digest(path)
    require(
        frozen["history"]
        == "424feee30c628ff8ff85af3afd426f52fa3f9edb75b891f3e8834096da045a2b"
        and frozen["area_report"] == gate.digest(prior.HERE / "receipt.json")
        and frozen["area_gold"] == gate.load(BASE)["graph"],
        "parent",
    )
    for ext in ("", ".gold", ".compiled"):
        require(
            gate.digest(BASE.with_suffix(ext))
            == gate.digest((prior.Q / "transfer71").with_suffix(ext)),
            "unpaired parent",
        )
    return frozen


def settings(frozen):
    return dict(
        graph=digest(
            canonical([frozen[k] for k in ("area_gold", "graph_edit", "bindings")])
        )
    )


def stop(row):
    ((reader, reason),) = [
        (k.split(".")[-1], v)
        for k, v in row.items()
        if k.startswith("semantic_lifting.")
    ]
    return [reader, reason]


def compare(g, u, ref, changed, fragments):
    rows, stops = compile_all(g, u)
    require(len(stops) == 339 and stops.keys() == ref["stops"].keys(), "denominator")
    require(
        rows.keys() == ref["rows"].keys() | fragments,
        "separate qualification required "
        + str(sorted(rows.keys() ^ (ref["rows"].keys() | fragments))),
    )
    require(
        all(canonical(rows[k]) == canonical(old) for k, old in ref["rows"].items()),
        "program or proof drift",
    )
    require(
        all(stops[k] == ref["stops"][k] for k in stops.keys() - changed),
        "unrelated refusal",
    )
    ids, alias = opaque(g, sorted(stops))
    other, refusals = compile_all(alias, u)
    expected = renamed(Slice({k: v["program"] for k, v in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({k: v["program"] for k, v in other.items()}),
        "opaque program drift",
    )
    decisions = {}
    for k in sorted(changed - fragments):
        reader, why = stop(stops[k])
        hidden = stop(refusals[ids[k]])
        require(
            reader == "areas"
            and hidden in ([reader, why], [reader, why.replace(k, ids[k])]),
            "opaque decision " + k,
        )
        decisions[k] = why
    return decisions, rows, ids, other


def components(g):
    """Independent reads on the six detailed treatments. No program construction."""
    r = Damage(indexed(with_locations(g)), {})
    out = {}
    for key in (*CLOUDS, MOON, "spell_web", "spell_wall_of_ice", "spell_wind_wall"):
        owner = key + ("_shape" if "wall" in key else "_area")
        m = dict(r.mechanics(owner))
        record = {}
        try:
            record["shape"] = areas.geometry(dict(m), r.node(key)["level"])
        except Review as exc:
            record["shape_stop"] = str(exc)
        if key in CLOUDS or key == "spell_web":
            record["continuous"] = areas.passive(
                r, m, r.links(owner, "uses_concept"), owner
            )
        if key in CLOUDS:
            hit = key + "_" + CLOUDS[key]
            fields = r.mechanics(hit)
            try:
                exposures.schedule(dict(fields))
            except Review as exc:
                record["schedule_stop"] = str(exc)
            else:
                raise AssertionError("unexpected source event")
        out[key] = record
    return out


def regress(g, u, rows, ids, other, p):
    count = prior.regression(g, u, rows, ids, other, p)
    suite = gate.load(prior.HERE / "control-cases.json")
    (k,) = suite
    prog = rows[k]["program"]
    result = prior.old.check(
        p, k, prog, ids[k], other[ids[k]]["program"], prior.old.cases(prog, suite[k])
    )
    require(
        result | dict(program=rows[k]["sha256"]) == gate.load(BASE)["new"][k],
        "insect drift",
    )
    area_keys = {
        n
        for n, row in rows.items()
        if "area" in row["program"]["ports"] and n not in CLOUDS
    }
    neg = prior.old.prior.check_graph(g, u, area_keys) + prior.adversaries(g, u, k)
    require(
        len(area_keys) == 13
        and neg == gate.load(BASE)["mutations"]
        and count + result["relabeled"] == 195,
        "coverage",
    )
    return dict(cases=195, mutations=neg)


def stationary(rows, ids, other, p):
    suites = gate.load(HERE / "cases.json")
    require(suites.keys() == CLOUDS.keys(), "controls")
    results = {}
    for k, suite in suites.items():
        prog = rows[k]["program"]
        require(
            not prog["held"] and prog["duration"]["concentration"], "component lifetime"
        )
        data = prior.old.check(
            p, k, prog, ids[k], other[ids[k]]["program"], prior.old.cases(prog, suite)
        )
        require(data["accepted"] == 7 and data["refused"] == 11, "fragment cases")
        results[k] = data | dict(program=rows[k]["sha256"])
    return results


def run(out, frozen):
    ref = gate.load(BASE.with_suffix(".compiled"))
    history = gate.load(HISTORY)
    held = set(history["facts"]) - gate.load(BASE)["new"].keys()
    require(
        len(held) == 259 and len(ref["rows"]) == 79 and held.isdisjoint(ref["rows"]),
        "holds",
    )
    require(
        all(
            stop(ref["stops"][k]) == history["arms"]["restored"]["stops"][k]
            for k in held
        ),
        "earlier decisions",
    )
    gold = BASE.with_suffix(".gold")
    src = gate.load(gold)["graph"]["sources"]
    p = dict(probe=prior.PROBE, bundle=prior.old.BUNDLE)
    results = dict(arms={}, roots=339, records=79)
    for arm in ("inventory", "whole", "crossing", "stationary"):
        candidate, text = read_gold(gold.read_bytes(), frozen["area_gold"])
        changed = intervention(candidate, text, held, arm, gate.load(BINDINGS))
        patch = digest(canonical([settings(frozen), arm, sorted(changed)]))
        raw = project_gold(
            candidate, text, release=src["release"], overlays=[*src["overlays"], patch]
        )
        g, u = read_gold(raw, digest(raw))
        require(u == text and candidate.evidence == g.evidence, "source drift")
        diagnostic = set(CLOUDS) if arm == "stationary" else set()
        decisions, rows, ids, other = compare(g, u, ref, changed, diagnostic)
        results["arms"][arm] = dict(graph=digest(raw), stops=decisions)
        print(arm, len(changed), "changed", len(decisions), "held", flush=True)
        if arm == "whole":
            results["components"] = components(g)
            results["prior"] = regress(g, u, rows, ids, other, p)
        elif arm == "stationary":
            results["fragments"] = stationary(rows, ids, other, p)
            require(
                regress(g, u, rows, ids, other, p) == results["prior"], "replay drift"
            )
    require(pins() == frozen, "pin drift")
    prior.old.write(out, canonical(results))
    return dict(
        roots=len(ref["stops"]),
        decisions=len(results["arms"]["inventory"]["stops"]),
        detailed=len(results["arms"]["whole"]["stops"]),
        records=len(ref["rows"]),
        opaque=len(results["arms"]) * len(ids),
        components=len(results["components"]),
        stationary=len(results["fragments"]),
        **results["prior"],
        **{
            k: sum(v[k] for v in results["fragments"].values())
            for k in ("accepted", "refused")
        },
    )


def main():
    frozen = pins()
    with gate.experiment(
        FAMILY,
        HERE / "plan.json",
        BASE,
        settings(frozen),
        frozen,
        check=len(sys.argv) == 1,
        construct=lambda: run(Path(sys.argv[1]), frozen),
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.digest(sys.argv[1]),
                gate.load(receipt)["measurements"],
            )


if __name__ == "__main__":
    main()
