"""Reconcile each source change with the printed summary and advancement grids."""

import csv
import os
import sys
from pathlib import Path
from copy import deepcopy
from collections import defaultdict, Counter

import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.rank_changes import change_rules
from semantic_lifting.reviewed import Review, canonical, digest, require
from evals.semantic_lifting.srd_effects.composition.foundations.graph_composition.study import (
    check_programs,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_selections import (
    oracle,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_selections.source import (
    spans,
    controls,
)
from .link import attach

here = Path(__file__).resolve().parent
baseline = here.parent / "rank_selection_worker/summary.json"


def freeze():
    return {
        k: gate.digest(os.environ[v])
        for k, v in dict(
            gold="SGOLD", index="SINDEX", program="SPROGRAM", book="SRD"
        ).items()
    }


def printed(pdf):
    rows = defaultdict(list)
    chars = list(spans(pdf))
    for page, x, y, font, size, v in chars:
        if page == 104 and x < 304 and font == "GillSans" and size == 9.5:
            rows[y].append((x, v))
    result = {}
    for values in rows.values():
        fields = [v for _, v in sorted(values)]
        if len(fields) != 3 or fields[2] not in ("Any", "One"):
            continue
        name, when, amount = fields
        owner = name.lower()
        require(
            owner not in result and when in ("Gain a level", "Finish a Long Rest"),
            "summary owner",
        )
        result[owner] = (when == "Gain a level", amount == "Any")
    require(len(result) == 8, "printed summary")
    return result, controls(iter(chars))


def compare(port, pdf):
    printed_rules, classes = printed(pdf)
    changes = port["selection"]["changes"]
    require(printed_rules.keys() == changes.keys(), "change population")
    trace = []
    counts = Counter()
    first = ["bard", "cleric"]
    for owner in first + sorted(set(changes) - set(first)):
        counts["controls" if owner in first else "transfer"] += 1
        counts["sources"] += 1
        advance, any_count = printed_rules[owner]
        source = classes[owner]
        column = source["columns"].index("Prepared Spells")
        rule = changes[owner]
        prior = 0
        for rank, values in enumerate(source["rows"], 1):
            total = int(values[column])
            require(total >= prior, "unsupported shrink")
            counts["ranks"] += 1
            for event in ["refresh", "advance"] if rank > 1 else ["refresh"]:
                existing = total if event == "refresh" else prior
                allowance = (
                    (existing if any_count else 1)
                    if (event == "advance") == advance
                    else 0
                )
                observed = (
                    (existing if rule["limit"] == "all" else 1)
                    if rule["event"] == event
                    else 0
                )
                require(allowance == observed, "replacement drift")
                trace.append([owner, rank, event, existing, total, allowance])
                counts["advances" if event == "advance" else "rests"] += 1
            prior = total
    return dict(counts), trace


def exercise(g, root, previous):
    edges = [e for e in g.edges if e["predicate"] == "selection_change"]
    original = g.edges
    selection = previous["ports"]["progression"]["selection"]
    # Prove the two controls with just their edges. Restore all sources for the joint compile.
    subset = {k: selection["sources"][k] for k in ("bard", "cleric")}
    g.edges = [
        e
        for e in original
        if e["predicate"] != "selection_change" or e["subject"] in subset
    ]
    try:
        policy = change_rules(g, root, dict(sources=subset), g.nodes.__getitem__)
        require(
            policy
            == {
                "bard": {"event": "advance", "limit": "one"},
                "cleric": {"event": "refresh", "limit": "all"},
            },
            "control",
        )
    finally:
        g.edges = original

    def reject():
        try:
            compile_ranks(g)
        except Review:
            return 1
        raise AssertionError("accepted contradictory change")

    bad = 0
    for key in ("subject", "object", "summary", "witness"):
        e = edges[0]
        old = e[key]
        e[key] = edges[1][key]
        bad += reject()
        e[key] = old
    g.edges.remove(edges[-1])
    bad += reject()
    g.edges.append(edges[-1])
    return bad


def run(out, check=False):
    frozen = freeze()

    def construct():
        require(__debug__, "disabled assertions")
        out.mkdir()
        g, units = read_gold(Path(os.environ["SGOLD"]).read_bytes(), frozen["gold"])
        original = compile_ranks(g)
        require(digest(canonical(original)) == frozen["program"], "previous choices")
        roles = gate.load(here / "roles.json")
        root = attach(g, roles)
        src = gate.load(os.environ["SGOLD"])["graph"]["sources"]
        raw = project_gold(
            g,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([roles, frozen]))],
        )
        g, units = read_gold(raw, digest(raw))
        rejected = exercise(g, root, original)
        program = compile_ranks(g)
        port = program["ports"]["progression"]
        control = deepcopy(port)
        del control["selection"]["changes"]
        require(control == original["ports"]["progression"], "previous ports")
        with open(os.environ["SINDEX"]) as f:
            ids = sorted(r["id"] for r in csv.DictReader(f) if r["kind"] == "spell")
        old, trace = oracle.compare(g, port, os.environ["SRD"], ids)
        require(
            trace == gate.load(here.parent / "rank_selections/summary.json")["trace"],
            "option trace",
        )
        stats, windows = compare(port, os.environ["SRD"])
        prior = gate.load(here.parent / "graph_composition/summary.json")
        rows, _ = check_programs(g, units, prior["programs"])
        stats.update(rejected=rejected, actions=len(rows), options=old["tiers"])
        require(
            len(rows) == 174 and freeze() == frozen and len(windows) == 312, "drift"
        )
        (out / "projection.gold").write_bytes(raw)
        (out / "program.json").write_bytes(canonical(program))
        (out / "windows.json").write_bytes(canonical(windows))
        report = dict(
            stats=stats,
            trace=digest(canonical(windows)),
            revision=digest(raw),
            program=digest(canonical(program)),
            previous=frozen["gold"],
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-changes",
        here / "plan.json",
        baseline,
        dict(change="transition"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
