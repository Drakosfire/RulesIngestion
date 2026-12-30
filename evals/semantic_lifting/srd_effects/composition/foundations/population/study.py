"""Gated replay. All generated data stays outside the checkout."""

import json
import os
import sys
from pathlib import Path
import gate
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.capabilities import attach, profile
from semantic_lifting.first_level import Space
from semantic_lifting.first_level_actor import Projection

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "party"
GRANTS = HERE.parent / "capabilities"
sys.path.extend([str(PRIOR), str(GRANTS)])


def reopen(files, freeze):
    raw = files["gold"].read_bytes()
    g, u = read_gold(raw, freeze["gold"])
    src = json.loads(raw)["graph"]["sources"]
    records = gate.load(files["sources"])
    additional = gate.load(files["transfer"])
    require(not records.keys() & additional.keys(), "duplicate grant")
    records.update(additional)
    attach(g, records)
    revised = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical(records))],
    )
    graph, units = read_gold(revised, digest(revised))
    programs, _ = compile_all(graph, units)
    built = profile(
        graph, programs, gate.load(files["economy"]), gate.load(files["standard"])
    )
    require(
        canonical(built) == files["funding"].read_bytes(),
        "installed profile changed " + digest(canonical(built)),
    )
    return graph, programs


def run(out):
    env = os.environ
    bundle = Path(env["AB"])
    old = Path(env["F"])
    files = dict(
        gold=Path(env["GOLD"]),
        srd=Path(env["SRD"]),
        catalog=Path(env["BASELINE"]),
        choices=PRIOR / "builds.py",
    )
    for k in ("funding", "standard", "economy"):
        files[k] = bundle / (k + ".json")
    for k in ("sources", "transfer"):
        files[k] = GRANTS / (k + ".json")
    frozen = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        import boundaries
        import prior
        import witnesses
        from obligations import Trace, inventory
        from projection import Combat, attack_worker

        out.mkdir()

        def save(name, x):
            (out / name).write_bytes(canonical(x))

        for row in (PRIOR / "expected.sha256").read_text().splitlines():
            pin, name = row.split()
            require(gate.digest(old / name) == pin, name)
        require(
            attack_worker.BUNDLE.resolve() == bundle.resolve(), "wrong Buddy bundle"
        )
        graph, programs = reopen(files, frozen)
        pr = Projection(Space(graph.nodes))
        s = pr.s
        controls = prior.compare(pr, gate.load(old / "characters.json"))
        require(controls == 12 and len(gate.load(old / "audit.json")) == 988, "prior")
        rejected = boundaries.exercise(s)
        boundaries.composition(pr)
        trace = Trace(
            graph,
            programs,
            pr,
            inventory(files["catalog"]),
            Path(env["E"]),
            bundle.parent,
        )
        axes = witnesses.axes(pr)
        save("scores.json", axes)
        host = Combat(pr)
        with (out / "cases.jsonl").open("w") as stream:

            def visit(group, key, x, a):
                observation = host.project(a)
                record = dict(
                    group=group,
                    config=x,
                    sha256=key,
                    actor=digest(canonical(a)),
                    combat=observation,
                )
                stream.write(json.dumps(record, sort_keys=True) + "\n")

            try:
                coverage = witnesses.exercise(pr, trace, visit)
                host.selections_test()
            finally:
                attack_worker.stop()
        save("combat.json", host.report())
        trace.link(host)
        save("obligations.json", [trace.entries[k] for k in sorted(trace.entries)])
        summary = dict(choices=coverage, trace=trace.report())
        require(not summary["trace"]["missing"], "unresolved Gold evidence")
        save("summary.json", summary)
        return dict(
            classes=len(s.jobs),
            backgrounds=len(s.origins),
            species=len(s.kinds),
            bases=axes["bases"],
            arrays=axes["arrays"],
            rejected=rejected,
            controls=controls,
            obligations=len(trace.entries),
            projections=host.count,
            options=coverage["covered"],
            witnesses=coverage["unique"],
            unverified_shared_clauses=len(trace.unproved),
        )

    with gate.experiment(
        "h4-level-one-space",
        HERE / "plan.json",
        GRANTS / "README.md",
        dict(population="legal"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
