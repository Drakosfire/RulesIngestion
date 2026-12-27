"""Only an offline replay. Bind native owners before calling the unchanged compiler."""

import json
import os
import sys
from pathlib import Path
from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from semantic_lifting.candidates import indexed
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice
from ..areas import study as prior
from ..areas.behavior import exercise
from ..held.run import write

gate = prior.gate
HERE = Path(__file__).resolve().parent
BASE = prior.ROOT / "transfer17"
PROBE = prior.ROOT / "target/debug/composition-probe"
BUNDLE = Path(os.environ["BB"])
FAMILY = "h4-area-reconciliation"
METRICS = "roots holds protected opaque bindings enriched relabeled accepted refused timing_cases negative_graph".split()


def freeze():
    def tree(root, files):
        return digest(
            canonical({str(p.relative_to(root)): gate.digest(p) for p in files})
        )

    ri = HERE.parents[4]
    re = Path(os.environ["RE"])
    pins = dict(
        implementation=tree(
            ri,
            (
                p
                for d in ("semantic_lifting", "scripts", "mechanical_definitions")
                for p in (ri / d).rglob("*.py")
            ),
        ),
        engine=tree(
            re, [*re.glob("src/**/*.rs"), re / "Cargo.toml", re / "Cargo.lock"]
        ),
        transport=tree(ri, (ri / "semantic_graph").rglob("*.py")),
        bundle=tree(BUNDLE, BUNDLE.glob("**/*.json")),
        harness=tree(
            HERE.parent,
            [
                *prior.HERE.glob("*.py"),
                HERE.parent / "contributions/behavior.py",
                HERE.parent / "held/run.py",
            ],
        ),
    )
    files = [
        BASE.with_suffix(".gold"),
        BASE.with_suffix(".compiled"),
        PROBE,
        HERE / "study.py",
        HERE / "claims.json",
        prior.HERE / "examples.json",
        prior.HERE / "additional.json",
        prior.TABLES / "areas.csv",
        Path(os.environ["OM"]) / "Research/preflight/srd-reconcile.md",
    ]
    pins.update({f.name: gate.digest(f) for f in files})
    before = gate.load(prior.HERE / "transfer.json")["freeze"]
    for key in (
        "implementation",
        "engine",
        "composition-probe",
        "bundle",
        "examples.json",
        "additional.json",
    ):
        require(before[key] == pins[key], "changed " + key)
    return pins


def patch(g, held, details):
    view = indexed(g)
    chosen = {}
    touched = set()
    expanded = set()
    for k in sorted(held):
        owners = sorted(view.links(k, "has_rule"))
        if k not in {
            "spell_insect_plague",
            "spell_incendiary_cloud",
            "spell_cloudkill",
        } and not (
            owners
            and all(
                g.nodes[o].get("semantics", {}).get("recipient") == "area"
                for o in owners
            )
        ):
            continue
        chosen[k] = owners
        for o in owners:
            node = g.nodes[o]
            roles = node["semantics"]
            require(
                "area_fields" not in roles and view.links(o, "supported_by"),
                "unbound or duplicate owner " + o,
            )
            if o in details:
                m = node.setdefault("mechanics", {})
                require(m.keys().isdisjoint(details[o]), "overwrite " + o)
                m.update(details[o])
                touched.add(o)
                expanded.add(k)
            roles["area_fields"] = sorted(node.get("mechanics", {}))
    require(touched == details.keys() and len(chosen) == 64, "binding cohort")
    require(len(expanded) == (6 if details else 0), "detail cohort")
    return chosen, sorted(expanded)


def measure(pins):
    base = gate.load(BASE)
    ref = gate.load(BASE.with_suffix(".compiled"))
    held = base["stops"]
    require(
        len(held) == 262
        and len(ref["rows"]) == 76
        and {k: r["sha256"] for k, r in ref["rows"].items()} == base["programs"],
        "baseline",
    )
    require(pins["transfer17.gold"] == base["graph"], "gold")
    raw = BASE.with_suffix(".gold").read_bytes()
    src = json.loads(raw)["graph"]["sources"]
    result = {}
    for arm, details in [("binding", {}), ("detail", gate.load(HERE / "claims.json"))]:
        g, units = read_gold(raw, base["graph"])
        chosen, expanded = patch(g, held, details)
        overlay = digest(canonical([chosen, details]))
        amended = project_gold(
            g, units, release=src["release"], overlays=[*src["overlays"], overlay]
        )
        graph, text = read_gold(amended, digest(amended))
        require(text == units and graph.evidence == g.evidence, "evidence")
        rows, stops = compile_all(graph, units)
        require(stops.keys() == ref["stops"].keys() and len(stops) == 339, "roots")
        require(
            canonical(rows) == canonical(ref["rows"]),
            "changed program requires independent behavioral review "
            + str(sorted(rows.keys() ^ ref["rows"].keys())),
        )
        require(
            all(stops[k] == ref["stops"][k] for k in stops.keys() - chosen.keys()),
            "other stop changed",
        )
        ids, alias = opaque(graph, sorted(stops))
        other, alias_stops = compile_all(alias, units)
        expected = renamed(
            Slice({k: r["program"] for k, r in rows.items()}, [], {}), ids
        )
        require(
            canonical(expected.nodes)
            == canonical({k: r["program"] for k, r in other.items()}),
            "opaque programs",
        )
        reader = "semantic_lifting.areas"
        for k in chosen:
            require(
                reader in stops[k] and stops[k][reader] == alias_stops[ids[k]][reader],
                "opaque refusal " + k,
            )
        options = prior.timing(graph, units, sorted(stops))
        require(
            {
                k: sorted(v["activation"]) if isinstance(v, dict) else v
                for k, v in options.items()
            }
            == base["modes"],
            "timing",
        )
        fresh = set(base["new"])
        neg = prior.check_graph(graph, units, fresh)
        cases, timing, counts = exercise(
            dict(probe=PROBE, bundle=BUNDLE),
            rows,
            other,
            ids,
            options,
            fresh,
            "transfer",
        )
        require(
            neg == base["negative_graph"]
            and cases == base["cases"]
            and timing == base["timing_cases"],
            "prior behavior",
        )
        result[arm] = dict(
            graph=digest(amended),
            expanded=expanded,
            stops={k: stops[k][reader] for k in chosen},
            behavior=digest(canonical([cases, timing])),
        )
    return result, dict(
        roots=len(stops),
        holds=len(held),
        protected=len(rows),
        opaque=len(other),
        bindings=len(chosen),
        enriched=len(expanded),
        negative_graph=neg,
        **counts,
    )


def main():
    pins = freeze()

    def construct():
        report, counts = measure(pins)
        require(pins == freeze(), "input drift")
        write(Path(sys.argv[1]), canonical(report))
        return counts

    with gate.experiment(
        FAMILY,
        HERE / "plan.json",
        BASE,
        {"graph": pins["claims.json"]},
        pins,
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
