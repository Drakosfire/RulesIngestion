"""Verify initial and later gains, with source order separate from the rank vector."""

import csv
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.rank_growth import growth
from semantic_lifting.progression import compile_ranks
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review, canonical, require, digest
from evals.semantic_lifting.srd_effects.composition.foundations.graph_composition.study import (
    check_programs,
)
from . import link, oracle

here = Path(__file__).resolve().parent


def freeze():
    return {
        key: gate.digest(os.environ[v])
        for key, v in dict(
            gold="BRG", program="BRPROGRAM", book="SRD", index="HINDEX"
        ).items()
    }


def check_source(g, root, prior, printed, roles):
    pair = {k: prior["tracks"][k] for k in ("fighter", "wizard")}
    sub = Slice(
        g.nodes,
        [
            e
            for e in g.edges
            if e["predicate"] != "growth_terms" or e["subject"] in pair
        ],
        g.evidence,
    )
    dev = growth(sub, root, pair, g.nodes.__getitem__)
    require(
        dev["sources"]
        == dict(
            fighter=dict(initial=10, faces=10, fixed=6),
            wizard=dict(initial=6, faces=6, fixed=4),
        ),
        "control",
    )
    with open(os.environ["HINDEX"]) as f:
        index = {r["id"] for r in csv.DictReader(f)}
    used = set(roles["basis"].values())
    for e in g.edges:
        if e["predicate"] == "growth_terms":
            used.update(e[k] for k in ("subject", "object", "source"))
    require(len(used) == 44 and used <= index, "catalog scope")
    require(printed.keys() == prior["tracks"].keys(), "class set")
    return dev


def decline(g, root, tracks):
    edges = [e for e in g.edges if e["predicate"] == "growth_terms"]
    faults = [
        (edges[0], k, edges[1][k]) for k in ("source", "object", "witness", "subject")
    ]
    faults.extend((edges[0], k, True) for k in ("initial", "faces", "fixed"))
    policy = next(e for e in g.edges if e["predicate"] == "growth_basis")
    faults.append((policy, "role", "unknown"))
    for node, k, val in faults:
        old = node[k]
        node[k] = val
        try:
            growth(g, root, tracks, g.nodes.__getitem__)
        except Review:
            pass
        else:
            raise AssertionError(k)
        finally:
            node[k] = old
    return len(faults)


def measure(port, dev, values):
    require(
        port == dict(dev, sources=port["sources"])
        and dev["sources"].items() <= port["sources"].items(),
        "control changed",
    )
    require(
        port["sources"]
        == {key: dict(initial=a, faces=a, fixed=b) for key, (a, b) in values.items()},
        "printed mismatch",
    )
    require(
        port["modifiers"] == [(n - 10) // 2 for n in range(1, 31)], "modifier bands"
    )
    counts = Counter(controls=2, transfer=len(values) - 2, tracks=len(values))
    trace = sha256()
    for kind, rows, query, expected in oracle.cases(values):
        counts[kind] += 1
        counts["holds"] += int("hold" in expected)
        trace.update(canonical([kind, rows, query, expected]))
    require(
        counts["single"] == 240
        and counts["paired"] == 25080
        and counts["scores"] == 360,
        "missing coordinates",
    )
    return dict(counts), trace.hexdigest()


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        g, texts = read_gold(Path(os.environ["BRG"]).read_bytes(), frozen["gold"])
        old = compile_ranks(g)
        require(digest(canonical(old)) == frozen["program"], "previous program changed")
        prior = old["ports"]["progression"]
        roles = gate.load(here / "roles.json")
        root = link.attach(g, roles)
        printed = oracle.printed(os.environ["SRD"])
        dev = check_source(g, root, prior, printed, roles)
        src = gate.load(os.environ["BRG"])["graph"]["sources"]
        raw = project_gold(
            g,
            texts,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([roles, frozen]))],
        )
        graph, units = read_gold(raw, digest(raw))
        program = compile_ranks(graph)
        port = program["ports"]["progression"]
        require(
            {k: v for k, v in port.items() if k != "growth"} == prior,
            "prior regression",
        )
        stats, trace = measure(port["growth"], dev, printed)
        count = decline(graph, root, prior["tracks"])
        require(compile_ranks(graph) == program, "restoration")
        baseline = gate.load(here.parent / "graph_composition/summary.json")
        rows, _ = check_programs(graph, units, baseline["programs"])
        require(len(rows) == 174 and frozen == freeze(), "parity")
        stats.update(prior=1, actions=len(rows), refused=count)
        (out / "projection.gold").write_bytes(raw)
        (out / "program.json").write_bytes(canonical(program))
        summary = dict(
            stats=stats,
            trace=trace,
            previous=frozen["gold"],
            revision=digest(raw),
            program=digest(canonical(program)),
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-growth",
        here / "plan.json",
        here.parent / "rank_branch_worker/summary.json",
        dict(growth="sources"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
