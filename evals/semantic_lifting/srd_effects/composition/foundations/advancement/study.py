"""Compare the printed source and the reopened Gold graph inside the registered gate."""

import csv
import os
import sys
from pathlib import Path
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import digest
from tables import attach, table
from semantic_lifting.reviewed import canonical, require
from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)
from source import controls

here = Path(__file__).resolve().parent


def run(out):
    files = {
        k: Path(os.environ[v])
        for k, v in dict(source="SRD", gold="LG", index="LI").items()
    }
    pins = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()
        source = controls(spans(files["source"]))
        graph, units = read_gold(files["gold"].read_bytes(), pins["gold"])
        with files["index"].open() as stream:
            rows = {row["id"]: row for row in csv.DictReader(stream)}
        metadata = attach(graph, source, rows, pins["source"])
        originals = gate.load(files["gold"])["graph"]["sources"]
        overlay = digest(canonical([pins, metadata]))
        raw = project_gold(
            graph,
            units,
            release=originals["release"],
            overlays=originals["overlays"] + [overlay],
        )
        check, _ = read_gold(raw, digest(raw))
        counts = {}
        measured = {}
        proof = {}
        for key, meta in metadata.items():
            require(check.nodes[key]["progression_witness"] == meta, "witness drift")
            ranks = table(check, key)
            axis = meta["axis"]
            counts[axis] = counts.get(axis, 0) + len(ranks)
            cells = sum(map(len, ranks.values()))
            blanks = sum(v is None for row in ranks.values() for v in row.values())
            measured[key] = dict(
                axis=axis, ranks=len(ranks), cells=cells, absent=blanks
            )
            proof[key] = digest(canonical(list(ranks.values())))
        stats = dict(
            classes=sum(m["axis"] == "class" for m in metadata.values()),
            ranks=counts["class"],
            values=sum(m["cells"] for m in measured.values()),
            thresholds=counts["total"],
            combined=counts["combined"],
            tables=len(metadata),
        )
        require(
            (stats["classes"], counts["class"], counts["total"], counts["combined"])
            == (12, 240, 20, 20),
            "rank coverage",
        )
        summary = dict(
            stats=stats,
            revision=digest(raw),
            overlay=overlay,
            measurements=measured,
            grid_hash=digest(canonical(proof)),
        )
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-advancement-tables",
        here / "plan.json",
        here.parent / "components/summary.json",
        dict(progression="all_cells"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
