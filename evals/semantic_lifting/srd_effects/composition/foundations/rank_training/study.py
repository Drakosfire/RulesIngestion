"""Check starting and later training against independent class and feature controls."""

import csv
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.rank_training import training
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
            gold="HPG", program="HPPROGRAM", book="SRD", index="SVI"
        ).items()
    }


def check_source(g, root, prior, printed, roles):
    pair = {k: prior["tracks"][k] for k in ("fighter", "wizard")}
    sub = Slice(
        g.nodes,
        [
            e
            for e in g.edges
            if e["predicate"] not in ("training_initial", "training_gain")
            or e["subject"] in pair
        ],
        g.evidence,
    )
    dev = training(sub, root, pair, g.nodes.__getitem__)
    require(
        not dev["grants"]
        and {k: r["axes"] for k, r in dev["initial"].items()}
        == {k: printed[k] for k in pair},
        "starting controls",
    )
    with open(os.environ["SVI"]) as f:
        index = {r["id"] for r in csv.DictReader(f)}
    used = set(roles["basis"].values())
    for e in g.edges:
        if e["predicate"].startswith("training_"):
            used.update(
                e[k] for k in ("subject", "object", "entry") if k in e and e[k] != root
            )
    require(len(used) == 52 and used <= index, "catalog scope")
    return dev


def decline(g, root, tracks):
    init = [e for e in g.edges if e["predicate"] == "training_initial"]
    gain = [e for e in g.edges if e["predicate"] == "training_gain"]
    basis = next(e for e in g.edges if e["predicate"] == "training_basis")
    faults = [
        (init[0], k, init[1][k]) for k in ("entry", "object", "witness", "subject")
    ]
    faults += [
        (gain[0], k, v)
        for k, v in [
            ("rank", True),
            ("anchor", "x"),
            ("axes", []),
            ("subject", gain[1]["subject"]),
        ]
    ]
    faults.append((basis, "role", "bad"))
    for obj, k, v in faults:
        old = obj[k]
        obj[k] = v
        try:
            training(g, root, tracks, g.nodes.__getitem__)
        except Review:
            pass
        else:
            raise AssertionError(k)
        finally:
            obj[k] = old
    return len(faults)


def measure(port, dev, values):
    data = port["training"]
    require(
        dev["initial"].items() <= data["initial"].items()
        and data == dict(dev, initial=data["initial"], grants=data["grants"]),
        "transfer changed controls",
    )
    require(
        data["axes"] == oracle.AXES
        and data["limit"] == 1
        and {k: v["axes"] for k, v in data["initial"].items()} == values
        and len(data["grants"]) == 2,
        "printed mismatch",
    )
    counts = Counter(
        controls=2,
        transfer=len(values) - 2,
        tracks=len(values),
        grants=len(data["grants"]),
    )
    trace = sha256()
    for kind, rows, query, expected in oracle.cases(values):
        ranks = dict(rows)
        bonus = port["levels"][sum(ranks.values()) - 1]["bonus"]
        first = query["first"]
        contributors = [(first, data["initial"][first]["axes"])]
        contributors.extend(
            (r["owner"], r["axes"])
            for r in data["grants"].values()
            if ranks.get(r["owner"], 0) >= r["rank"]
        )
        for axis, score in query["scores"].items():
            owners = sorted(k for k, axes in contributors if axis in axes)
            result = port["growth"]["modifiers"][score - 1] + bonus * min(
                len(owners), data["limit"]
            )
            require(
                expected[axis] == dict(owners=owners, value=result),
                "derived save mismatch",
            )
            counts["overlaps"] += int(len(owners) > 1)
        counts[kind] += 1
        trace.update(canonical([kind, rows, query, expected]))
    require(
        counts["single"] == 240
        and counts["paired"] == 25080
        and counts["scores"] == 360
        and counts["overlaps"] > 0,
        "coverage",
    )
    return dict(counts), trace.hexdigest()


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        g, texts = read_gold(Path(os.environ["HPG"]).read_bytes(), frozen["gold"])
        old = compile_ranks(g)
        require(digest(canonical(old)) == frozen["program"], "previous program changed")
        prior = old["ports"]["progression"]
        roles = gate.load(here / "roles.json")
        root = link.attach(g, roles, prior["tracks"])
        printed = oracle.printed(os.environ["SRD"])
        dev = check_source(g, root, prior, printed, roles)
        src = gate.load(os.environ["HPG"])["graph"]["sources"]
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
            {k: v for k, v in port.items() if k != "training"} == prior,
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
        "h4-rank-training",
        here / "plan.json",
        here.parent / "rank_observations/summary.json",
        dict(training="sources"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
