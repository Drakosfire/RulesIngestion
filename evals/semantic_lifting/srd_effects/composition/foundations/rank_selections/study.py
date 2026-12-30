"""Compare selection domains against independently read source tables."""

import csv
import os
import sys
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import Review, canonical, digest, require
from evals.semantic_lifting.srd_effects.composition.foundations.graph_composition.study import (
    check_programs,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_selections import (
    anchors,
    oracle,
    link,
)
from pathlib import Path

import gate

here = Path(__file__).resolve().parent
baseline = here.parent / "rank_pool_worker/summary.json"


def freeze():
    return {
        k: gate.digest(path)
        for page in anchors.PAGES
        for k, path in anchors.files(page).items()
    } | {
        k: gate.digest(os.environ[v])
        for k, v in zip(
            ["gold", "index", "book", "program"],
            ["POOLG", "SINDEX", "SRD", "POOLPROGRAM"],
            strict=True,
        )
    }


def experiment(check, construct=None):
    return gate.experiment(
        "h4-rank-selections-evidence",
        here / "grounded.json",
        baseline,
        dict(choices="ranked"),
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
    for predicate, field, bad in [
        ("selection_limits", "prepared", "absent"),
        ("selection_limits", "subject", "unknown"),
        ("selection_limits", "legend", "missing"),
        ("class_list_for", "object", "unknown"),
    ]:
        edge = next(e for e in g.edges if e["predicate"] == predicate)
        old = edge[field]
        edge[field] = bad
        count += attempt()
        edge[field] = old
    for field in ("multi_preparation", "multi_higher_slots"):
        m = g.nodes[field]["mechanics"]
        old = g.nodes[field]["mechanics"]
        g.nodes[field]["mechanics"] = {k: True for k in m}
        count += attempt()
        g.nodes[field]["mechanics"] = old
    book = next(
        n["mechanics"]
        for n in g.nodes.values()
        if isinstance(n.get("mechanics"), dict)
        and n["mechanics"].get("requires_book_membership")
        and "preparation_count_source" in n["mechanics"]
    )
    book["requires_book_membership"] = False
    count += attempt()
    book["requires_book_membership"] = True
    listing = next(n for n in g.nodes.values() if "selection_witness" in n)
    row = listing["rows"].pop()
    count += attempt()
    listing["rows"].append(row)
    return count


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        require(__debug__, "disabled assertions")
        g, units = read_gold(Path(os.environ["POOLG"]).read_bytes(), frozen["gold"])
        rules = gate.load(here / "roles.json")
        original = compile_ranks(g)
        require(digest(canonical(original)) == frozen["program"], "capacity drift")
        count = anchors.attach(g, units, frozen)
        link.attach(g, rules)
        src = gate.load(os.environ["POOLG"])["graph"]["sources"]
        raw = project_gold(
            g,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([rules, frozen]))],
        )
        g, units = read_gold(raw, digest(raw))
        program = compile_ranks(g)
        port = program["ports"]["progression"]
        require(
            {k: v for k, v in port.items() if k != "selection"}
            == original["ports"]["progression"],
            "prior rank drift",
        )
        with open(os.environ["SINDEX"]) as f:
            ids = sorted(r["id"] for r in csv.DictReader(f) if r["kind"] == "spell")
        stats, trace = oracle.compare(g, port, os.environ["SRD"], ids)
        stats["anchors"] = count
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
