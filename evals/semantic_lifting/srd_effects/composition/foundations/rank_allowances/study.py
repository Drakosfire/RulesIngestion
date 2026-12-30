"""Compare resource maxima with the physical class rows on the same rank axes."""

import csv
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.rank_allowances import allowances
from semantic_lifting.progression import compile_ranks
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
            gold="RCG", program="SVPROGRAM", book="SRD", index="RCI", funding="RCF"
        ).items()
    }


def check_source(g, prior, roles):
    accounts = gate.load(os.environ["RCF"])["program"]["ports"]["funding"]["accounts"]
    controls = {k: roles[k] for k in ("fighter_second_wind_uses", "rage_uses")}
    root = link.attach(g, controls, prior["tracks"])
    dev = compile_ranks(g)["ports"]["progression"]["allowances"]
    require(dev.keys() == controls.keys(), "controls")
    for k, d in dev.items():
        require(
            d["rank"] == 1
            and int(prior["tracks"][d["owner"]]["rows"][0][d["column"]])
            == accounts[k]["capacity"],
            "installed level one",
        )
    link.attach(
        g, {k: v for k, v in roles.items() if k not in controls}, prior["tracks"]
    )
    with open(os.environ["RCI"]) as f:
        index = {r["id"]: r for r in csv.DictReader(f)}
    for e in g.edges:
        if e["predicate"] == "allowance_limit":
            ref = index[e["subject"]]
            require(
                ref["feature_owner"] == e["owner"]
                and index[e["owner"]]["progression_table"] == e["object"],
                "catalog owner",
            )
    return root, dev


def decline(g, root, tracks):
    edges = [e for e in g.edges if e["predicate"] == "allowance_limit"]
    missing = edges[0]
    first = next(e for e in edges if e["rank"] == 1)
    faults = [
        (missing, k, edges[1][k])
        for k in ("owner", "subject", "object", "anchor", "witness")
    ]
    faults.extend([(first, "rank", True), (first, "column", "unknown")])
    faults.append(
        (g.nodes[root]["rank_policy"]["allowances"], first["subject"], ["unknown"])
    )
    for obj, k, v in faults:
        old = obj[k]
        obj[k] = v
        try:
            allowances(g, root, tracks, g.nodes.__getitem__)
        except Review:
            pass
        else:
            raise AssertionError(k)
        finally:
            obj[k] = old
    return len(faults)


def measure(port, dev, values):
    terms = port["allowances"]
    require(dev.items() <= terms.items() and len(terms) == 8, "resource transfer")
    counts = Counter(
        controls=len(dev), transfer=len(terms) - len(dev), columns=len(terms)
    )
    trace = sha256()
    for kind, rows, expected in oracle.cases(values):
        ranks = dict(rows)
        observed = {}
        for k, d in terms.items():
            owner = d["owner"]
            if owner not in ranks:
                continue
            rank = ranks[owner]
            if kind == "single":
                counts["cells"] += 1
                counts["absent"] += int(rank < d["rank"])
            if rank >= d["rank"]:
                value = port["tracks"][owner]["rows"][rank - 1][d["column"]]
                observed[k] = dict(owner=owner, column=d["column"], capacity=int(value))
        require(observed == expected, "printed allowance mismatch")
        counts[kind] += 1
        counts["overlaps"] += int(
            len({r["column"] for r in expected.values()}) < len(expected)
        )
        trace.update(canonical([kind, rows, expected]))
    require(
        counts["single"] == 240
        and counts["paired"] == 25080
        and counts["cells"] == 160
        and counts["absent"] == 6
        and counts["overlaps"] == 272,
        "coverage",
    )
    return dict(counts), trace.hexdigest()


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        g, texts = read_gold(Path(os.environ["RCG"]).read_bytes(), frozen["gold"])
        old = compile_ranks(g)
        require(digest(canonical(old)) == frozen["program"], "previous program changed")
        prior = old["ports"]["progression"]
        roles = gate.load(here / "roles.json")
        root, dev = check_source(g, prior, roles)
        printed = oracle.printed(os.environ["SRD"])
        src = gate.load(os.environ["RCG"])["graph"]["sources"]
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
            {k: v for k, v in port.items() if k != "allowances"} == prior,
            "prior regression",
        )
        stats, trace = measure(port, dev, printed)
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
        "h4-rank-allowances",
        here / "plan.json",
        here.parent / "rank_training_worker/summary.json",
        dict(allowances="sources"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
