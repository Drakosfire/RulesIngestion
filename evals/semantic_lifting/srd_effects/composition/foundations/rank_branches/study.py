"""Compare eligible occurrences with the printed schedule and catalog."""

import csv
from itertools import permutations
from hashlib import sha256
from pathlib import Path
import os
import sys
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.srd_program import Slice
from semantic_lifting.rank_branches import compile_branches
from semantic_lifting.reviewed import Review, canonical, require, digest
from evals.semantic_lifting.srd_effects.composition.foundations.graph_composition.study import (
    check_programs,
)
from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)
from evals.semantic_lifting.srd_effects.composition.foundations.class_features import (
    boundaries,
    features,
)
from . import inputs, link, physical


def control(g, root, tracks):
    subset = {key: tracks[key] for key in ("fighter", "wizard")}
    owners = subset.keys() | {
        e["object"]
        for e in g.edges
        if e["predicate"] == "branch_choice" and e["subject"] in subset
    }
    graph = Slice(
        g.nodes,
        [
            e
            for e in g.edges
            if (e["predicate"] != "branch_choice" or e["subject"] in subset)
            and (e["predicate"] != "feature_evidence_for" or e["object"] in owners)
        ],
        g.evidence,
    )

    def cite(key):
        links = graph.links(key, "supported_by")
        require(links and links <= graph.evidence.keys(), "control support")
        return graph.nodes[key]

    picked = compile_branches(graph, root, subset, cite)
    for key, row in picked.items():
        require(
            row["at"] == 3
            and len(row["branches"]) == 1
            and any(
                h["owner"] != key and h["rank"] == 3
                for h in row["definitions"].values()
            ),
            "control opening",
        )
    return picked


def reject(g):
    def rejected():
        try:
            compile_ranks(g)
        except Review:
            return 1
        raise AssertionError("accepted contradictory schedule")

    count = 0
    edges = [e for e in g.edges if e["predicate"] == "branch_choice"]
    for field in ("subject", "object", "rule", "table", "witness"):
        first = edges[0]
        old = first[field]
        first[field] = edges[1][field]
        count += rejected()
        first[field] = old
    e = next(e for e in g.edges if e["predicate"] == "feature_evidence_for")
    e["rank"] += 1
    count += rejected()
    e["rank"] -= 1
    return count


def compare(g, port):
    root = inputs.here.parent
    report = boundaries.measure(g)
    require(
        report == gate.load(root / "class_features/summary.json")["report"],
        "source schedule changed",
    )
    with open(os.environ["BINDEX"]) as f:
        index = {r["id"]: r for r in csv.DictReader(f) if r["feature_anchor"]}
    refs = {
        ref: pos
        for branch in port.values()
        for pos, h in branch["definitions"].items()
        for ref in h["refs"]
    }
    require(
        refs == {k: r["feature_anchor"] for k, r in index.items()}, "catalog mismatch"
    )
    heads, branches = features.headings(list(spans(os.environ["SRD"])), g)
    first = ["fighter", "wizard"]
    require(branches.keys() == port.keys(), "source population")
    trace = sha256()
    results = {}
    stats = dict(
        controls=2,
        transfer=len(port) - 2,
        headings=len(heads),
        anchors=len(refs),
        occurrences=report["occurrences"],
        repeats=report["modes"]["repeat"],
        rules=len(branches),
        selected=0,
        unresolved=0,
        pairs=0,
    )
    for owner in first + sorted(port.keys() - set(first)):
        profile = port[owner]
        branch = branches[owner]
        require(set(profile["branches"]) == {branch}, "selection")
        owned = {k: h for k, h in heads.items() if h["job"] == owner}
        require(owned.keys() == profile["definitions"].keys(), "heading set")
        for pos, h in owned.items():
            d = profile["definitions"][pos]
            require(
                all(h[k] == d[k] for k in ("rank", "owner", "title")), "printed heading"
            )
        require(
            profile["at"]
            == min(h["rank"] for h in owned.values() if h["owner"] == branch),
            "choice timing",
        )
        for rank in range(1, 21):
            for pick in [None] + ([branch] if rank >= profile["at"] else []):
                active = [
                    (q["rank"], q["index"], pos)
                    for q in profile["entries"]
                    if q["rank"] <= rank
                    for pos in q["anchors"]
                    if owned[pos]["owner"] in (owner, pick)
                ]
                expected = {
                    k
                    for k, h in owned.items()
                    if h["rank"] <= rank and h["owner"] in (owner, pick)
                }
                require(expected == {a for _, _, a in active}, "activation drift")
                for pos in expected:
                    r = index[profile["definitions"][pos]["refs"][0]]
                    require(
                        [n for n, _, a in active if a == pos]
                        == [
                            int(v)
                            for v in r["feature_ranks"].split("|")
                            if int(v) <= rank
                        ],
                        "repeat drift",
                    )
                results[owner, rank, pick] = digest(canonical(active))
                if rank >= profile["at"]:
                    stats["selected" if pick else "unresolved"] += 1
                trace.update(canonical([owner, rank, pick, results[owner, rank, pick]]))
    for a, b in permutations(sorted(port), 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                packet = [
                    [x, n, results[x, n, branches[x] if n >= port[x]["at"] else None]]
                    for x, n in [(a, i), (b, j)]
                ]
                trace.update(canonical(packet))
                stats["pairs"] += 1
    require(stats["pairs"] == 25080, "pair domain")
    return stats, trace.hexdigest()


def run(out, check=False):
    frozen = inputs.freeze()

    def build():
        out.mkdir()
        require(__debug__, "disabled assertions")
        g, units = read_gold(Path(os.environ["CHG"]).read_bytes(), frozen["gold"])
        original = compile_ranks(g)
        require(digest(canonical(original)) == frozen["program"], "prior drift")
        count = physical.attach(g, units, frozen)
        root, changed = link.attach(g)
        src = gate.load(os.environ["CHG"])["graph"]["sources"]
        raw = project_gold(
            g,
            units,
            release=src["release"],
            overlays=src["overlays"]
            + [digest(canonical([frozen, root, changed, physical.LOCATIONS]))],
        )
        g, units = read_gold(raw, digest(raw))
        dev = control(g, root, original["ports"]["progression"]["tracks"])
        program = compile_ranks(g)
        port = program["ports"]["progression"]
        require(
            {k: v for k, v in port.items() if k != "branches"}
            == original["ports"]["progression"],
            "prior mismatch",
        )
        require(dev == {k: port["branches"][k] for k in dev}, "control drift")
        stats, trace = compare(g, port["branches"])
        stats.update(
            prior=1, invalid=reject(g), physical=count, completed_roles=len(changed)
        )
        require(compile_ranks(g) == program, "restoration")
        old = gate.load(inputs.here.parent / "graph_composition/summary.json")
        rows, _ = check_programs(g, units, old["programs"])
        stats["actions"] = len(rows)
        require(stats["actions"] == 174 and inputs.freeze() == frozen, "regression")
        (out / "projection.gold").write_bytes(raw)
        (out / "program.json").write_bytes(canonical(program))
        receipt = dict(
            stats=stats,
            trace=trace,
            previous=frozen["gold"],
            revision=digest(raw),
            program=digest(canonical(program)),
        )
        (out / "summary.json").write_bytes(canonical(receipt) + b"\n")
        return stats

    with inputs.experiment(frozen, build, check) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
