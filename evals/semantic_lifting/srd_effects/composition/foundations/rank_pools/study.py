"""Compare pool relationships against independently read source tables."""

import csv
import os
import sys
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import Review, canonical, digest, require
from evals.semantic_lifting.srd_effects.composition.foundations.graph_composition.study import (
    check_programs,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_pools import (
    oracle,
    link,
    example,
)
from pathlib import Path

import gate
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.physical import (
    files,
)

here = Path(__file__).resolve().parent
baseline = here.parent / "rank_entry_worker/summary.json"


def freeze():
    return {
        label: gate.digest(path) for p in (25, 26) for label, path in files(p).items()
    } | {
        k: gate.digest(os.environ[v])
        for k, v in zip(
            ["gold", "index", "book", "program"],
            ["ENTRYG", "PINDEX", "SRD", "ENTRYPROGRAM"],
            strict=True,
        )
    }


def experiment(check, construct=None):
    return gate.experiment(
        "h4-rank-pools",
        here / "plan.json",
        baseline,
        dict(pools="compiled"),
        freeze(),
        construct=construct,
        check=check,
    )


def reject(g):
    def attempt():
        try:
            compile_ranks(g)
        except Review:
            return 1
        raise AssertionError("accepted missing or conflicting source")

    count = 0
    for i, edge in enumerate(g.edges):
        if not edge["predicate"].startswith("pool_"):
            continue
        g.edges.pop(i)
        count += attempt()
        g.edges.insert(i, edge)
        g.edges.append(edge.copy())
        count += attempt()
        g.edges.pop()
    for predicate, field, wrong in [
        ("pool_contributes", "group", "absent"),
        ("pool_contributes", "fields", []),
        ("pool_local_schedule", "refs", []),
        ("pool_local_schedule", "object", "unknown"),
        ("pool_independent", "object", "bard_spell_slots"),
    ]:
        edge = next(e for e in g.edges if e["predicate"] == predicate)
        old = edge[field]
        edge[field] = wrong
        count += attempt()
        edge[field] = old
    return count


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        require(__debug__, "disabled assertions")
        g, units = read_gold(Path(os.environ["ENTRYG"]).read_bytes(), frozen["gold"])
        rules = gate.load(here / "roles.json")
        original = compile_ranks(g)
        require(digest(canonical(original)) == frozen["program"], "entry drift")
        pages = gate.load(here / "pages.json")
        example.bind(g, units, rules["example"], frozen["book"], pages)
        link.attach(g, rules)
        src = gate.load(os.environ["ENTRYG"])["graph"]["sources"]
        raw = project_gold(
            g,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([rules, pages]))],
        )
        g, units = read_gold(raw, digest(raw))
        program = compile_ranks(g)
        port = program["ports"]["progression"]
        require(
            {k: v for k, v in port.items() if k != "pools"}
            == original["ports"]["progression"],
            "prior rank drift",
        )
        with open(os.environ["PINDEX"]) as f:
            keys = sorted(
                r["id"] for r in csv.DictReader(f) if r["source_family"] == "class"
            )
        require(keys == sorted(port["tracks"]) and len(keys) == 12, "track population")
        sample = g.nodes[rules["example"]]["mechanics"]["class_levels"]
        stats, trace = oracle.compare(port, keys, os.environ["SRD"], sample)
        stats["sources"] = len(port["pools"]["sources"]) + len(
            port["pools"]["independent"]
        )
        stats["invalid"] = reject(g)
        require(compile_ranks(g) == program, "bad restoration")
        prior = gate.load(here.parent / "graph_composition/summary.json")
        rows, _ = check_programs(g, units, prior["programs"])
        stats["parity"] = len(rows)
        require(len(rows) == 174 and freeze() == frozen, "drift")
        (out / "projection.gold").write_bytes(raw)
        (out / "program.json").write_bytes(canonical(program))
        report = dict(
            trace=trace,
            program=digest(canonical(program)),
            revision=digest(raw),
            previous=frozen["gold"],
            stats=stats,
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with experiment(check, construct) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
