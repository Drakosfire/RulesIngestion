"""Compare the printed source and the reopened Gold graph inside the registered gate."""

import csv
import os
import sys
from pathlib import Path
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, require
from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)
from boundaries import attach, enrich, measure
from semantic_lifting.gold_space import project_gold
from semantic_lifting.reviewed import digest
from features import headings, passages, probe

here = Path(__file__).resolve().parent


def run(out):
    files = {
        k: Path(os.environ[v])
        for k, v in dict(source="SRD", gold="CG", index="CI_FILE").items()
    }
    pins = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()
        items = list(spans(files["source"]))
        graph, units = read_gold(files["gold"].read_bytes(), pins["gold"])
        with files["index"].open() as stream:
            rows = {row["id"]: row for row in csv.DictReader(stream)}
        heads, branches = headings(items, graph)
        body = passages(items, heads)
        found = probe(graph, units, heads, body)
        review = gate.load(here / "review.json")
        attach(graph, heads, found, rows, review, pins["source"])
        enrich(graph, heads, branches, rows)
        source = gate.load(files["gold"])["graph"]["sources"]
        overlay = digest(canonical([pins, review, found, heads]))
        raw = project_gold(
            graph,
            units,
            release=source["release"],
            overlays=source["overlays"] + [overlay],
        )
        reopened, _ = read_gold(raw, digest(raw))
        report = measure(reopened)
        stats = {k: v for k, v in report.items() if type(v) is int}
        stats["ranks"] = sum(
            len(graph.nodes[rows[j]["progression_table"]]["rows"]) for j in branches
        )
        require(
            (stats["classes"], stats["subclasses"], stats["ranks"]) == (12, 12, 240),
            "root coverage",
        )
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    report=report,
                    stats=stats,
                    revision=digest(raw),
                    overlay=overlay,
                    rank_tagged=sum("class_level" in v for v in graph.nodes.values()),
                    manual=sum(len(v) for v in review.values()),
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-class-features",
        here / "plan.json",
        here.parent / "advancement/summary.json",
        dict(features="boundaries"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
