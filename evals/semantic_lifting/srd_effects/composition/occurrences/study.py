"""Reopen Gold and replay common actions with unchanged consumer pins in transfer."""

from pathlib import Path
import os
import sys
import json
from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.srd_program import Slice
from ..reconcile.study import BASE, BUNDLE, gate, prior, write
from ..areas.behavior import check, exercise
from .overlay import apply

HERE = Path(__file__).resolve().parent
Y = Path(os.environ["Y"])
PROBE = Y / "target/debug/composition-probe"
FAMILY = "h4-occurrences-"
METRICS = "roots prior opaque previous_cases timing_cases refused accepted negative_graph".split()


def pins(stage):
    ri = HERE.parents[4]
    re = Path(os.environ["RE"])

    def tree(root, files):
        return digest(
            canonical({str(p.relative_to(root)): gate.digest(p) for p in files})
        )

    frozen = dict(
        compiler=tree(
            ri,
            (
                p
                for d in (
                    "semantic_lifting",
                    "scripts",
                    "mechanical_definitions",
                    "semantic_graph",
                )
                for p in (ri / d).rglob("*.py")
            ),
        ),
        engine=tree(
            re, [*re.glob("src/**/*.rs"), re / "Cargo.toml", re / "Cargo.lock"]
        ),
        harness=tree(
            HERE.parent,
            [
                *prior.HERE.glob("*.py"),
                HERE.parent / "held/run.py",
                HERE.parent / "contributions/behavior.py",
                HERE.parent / "contributions/study.py",
                HERE.parent / "reconcile/study.py",
            ],
        ),
        bundle=tree(BUNDLE, BUNDLE.glob("**/*.json")),
    )
    files = [
        BASE,
        BASE.with_suffix(".gold"),
        BASE.with_suffix(".compiled"),
        PROBE,
        HERE / "study.py",
        HERE / "overlay.py",
        HERE / "thorns.json",
        HERE / "controls.json",
        prior.HERE / "examples.json",
        prior.HERE / "additional.json",
        Path(os.environ["OM"]) / "Research/preflight/srd-occurrences.md",
    ]
    if stage == "transfer":
        files.extend(
            [HERE / "more.json", HERE / "additional-cases.json", Y / "proof17"]
        )
    frozen.update({p.name: gate.digest(p) for p in files})
    old = gate.load(HERE.parent / "reconcile/plan.json")["freeze"]
    for name in (
        "transfer17.gold",
        "transfer17.compiled",
        "bundle",
        "examples.json",
        "additional.json",
    ):
        require(old[name] == frozen[name], "input drift " + name)
    if stage == "transfer":
        before = gate.load(HERE / "proof.json")["freeze"]
        require(all(frozen[k] == v for k, v in before.items()), "consumer drift")
    return frozen


def cases(program, suite):
    # Substitute the two stable subscription digests in observations and assertions.
    # The oracle fixes the exact expected predicates, independent of actual behavior.
    steps = program["ports"]["area"]["subscriptions"]
    require(len(steps) == len(suite["bindings"]), "step count")
    raw = json.dumps(suite["cases"], ensure_ascii=False)
    for label, spec in suite["bindings"].items():
        ids = [k for k, s in steps.items() if s["when"] == spec["when"]]
        require(
            len(ids) == 1
            and steps[ids[0]]["pool"]["kind"] == spec["kind"]
            and steps[ids[0]]["once"] == spec["once"],
            "step contract",
        )
        raw = raw.replace(label, ids[0])
    return json.loads(raw)


def publish(stage):
    raw = BASE.with_suffix(".gold").read_bytes()
    g, units = read_gold(raw, gate.load(BASE)["graph"])
    src = json.loads(raw)["graph"]["sources"]
    hashes = src["overlays"].copy()
    for name in ["thorns"] if stage == "proof" else ["thorns", "more"]:
        patch = gate.load(HERE / (name + ".json"))
        hashes.append(digest(canonical(patch)))
        if "owners" in patch:
            apply(g, patch["owners"])
            for item in patch["qualifiers"]:
                node = g.nodes[item["node"]]
                require(
                    set(item["sources"]) <= set(g.links(item["node"], "supported_by"))
                    and item["sources"],
                    "evidence",
                )
                for path, change in item["fields"].items():
                    *parents, k = path.split(".")
                    obj = node
                    for part in parents:
                        obj = obj[part]
                    require(obj.get(k) == change["before"], "unexpected previous role")
                    obj[k] = change["after"]
                for role, target in item["links"].items():
                    require(
                        target in g.nodes
                        and not g.links(item["node"], "uses_concept", role),
                        "ambiguous additional context",
                    )
                    g.edges.append(
                        dict(
                            subject=item["node"],
                            predicate="uses_concept",
                            object=target,
                            role=role,
                        )
                    )
        else:
            apply(g, patch)
    raw = project_gold(g, units, release=src["release"], overlays=hashes)
    graph, text = read_gold(raw, digest(raw))
    require(text == units and graph.evidence == g.evidence, "evidence drift")
    return graph, units, raw


def run(stage, out):
    ref = gate.load(BASE.with_suffix(".compiled"))
    base = gate.load(BASE)
    g, units, raw = publish(stage)
    rows, stops = compile_all(g, units)
    suites = gate.load(HERE / "controls.json")
    if stage == "transfer":
        extra = gate.load(HERE / "additional-cases.json")
        require(not extra.keys() & suites.keys(), "cohort overlap")
        suites.update(extra)
    expected = set(suites)
    require(
        len(stops) == 339
        and stops.keys() == ref["stops"].keys()
        and len(ref["rows"]) == 76,
        "baseline",
    )
    require(
        all(canonical(rows.get(k)) == canonical(v) for k, v in ref["rows"].items()),
        "prior program drift",
    )
    unexpected = rows.keys() - ref["rows"].keys() - expected
    require(not unexpected, "unreviewed program " + str(unexpected))
    require(
        all(stops[k] == ref["stops"][k] for k in stops.keys() - expected),
        "unrelated refusal",
    )
    ids, alias = opaque(g, sorted(stops))
    other, fail = compile_all(alias, units)
    renamed_programs = renamed(
        Slice({k: r["program"] for k, r in rows.items()}, [], {}), ids
    )
    require(
        canonical(renamed_programs.nodes)
        == canonical({k: r["program"] for k, r in other.items()}),
        "opaque",
    )
    options = prior.timing(g, units, sorted(stops))
    require(
        {
            k: sorted(v["activation"]) if isinstance(v, dict) else v
            for k, v in options.items()
        }
        == base["modes"],
        "timing",
    )
    p = dict(probe=PROBE, bundle=BUNDLE)
    old, timing, counts = exercise(
        p, rows, other, ids, options, set(base["new"]), "transfer"
    )
    require(old == base["cases"] and timing == base["timing_cases"], "prior traces")
    neg = prior.check_graph(g, units, set(base["new"]))
    require(neg == base["negative_graph"], "adversaries")
    new = {}
    held = {}
    for k, suite in sorted(suites.items()):
        if k not in rows:
            reason = {
                r: v for r, v in stops[k].items() if r.startswith("semantic_lifting.")
            }
            print(k, reason, flush=True)
            require(
                stage == "transfer"
                and len(reason) == 1
                and all(fail[ids[k]].get(r) == v for r, v in reason.items()),
                "unexpected refusal",
            )
            held[k] = reason
            continue
        prog = rows[k]["program"]
        require(not prog["held"] and "cases" in suite, "independent behavior required")
        record = check(p, k, prog, ids[k], other[ids[k]]["program"], cases(prog, suite))
        require(
            record["accepted"] >= 3 and record["refused"] >= 5, "insufficient cases"
        )
        new[k] = record | dict(program=rows[k]["sha256"])
    require(
        len(new) + len(held) == (1 if stage == "proof" else 3), "comparison population"
    )
    if stage == "transfer":
        proof = gate.load(Y / "proof17")
        require(
            all(new.get(k) == v for k, v in proof["new"].items()), "control changed"
        )
    negative = prior.check_graph(g, units, new.keys())
    report = dict(
        graph=digest(raw),
        new=new,
        held=held,
        negative_graph=negative,
        prior_cases=counts,
        roots=len(stops),
        programs=len(rows),
    )
    write(out.with_suffix(".gold"), raw)
    write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    write(out, canonical(report))
    return dict(
        roots=len(stops),
        prior=len(ref["rows"]),
        opaque=len(other),
        previous_cases=counts["relabeled"],
        timing_cases=counts["timing_cases"],
        negative_graph=negative,
        accepted=sum(v["accepted"] for v in new.values()),
        refused=sum(v["refused"] for v in new.values()),
        transfer=len(suites) - 1,
    )


def config(stage, freeze):
    if stage == "transfer":
        return {"graph": freeze["more.json"]}
    return {
        "implementation": digest(
            canonical([freeze[k] for k in ("compiler", "engine", "thorns.json")])
        )
    }


def main():
    stage = sys.argv[1]
    require(stage in ("proof", "transfer"), "stage")
    freeze = pins(stage)

    def construct():
        observed = run(stage, Path(sys.argv[2]))
        require(pins(stage) == freeze, "drift")
        return observed

    reference = Y / "proof17" if stage == "transfer" else BASE
    with gate.experiment(
        FAMILY + stage,
        HERE / (stage + ".json"),
        reference,
        config(stage, freeze),
        freeze,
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
