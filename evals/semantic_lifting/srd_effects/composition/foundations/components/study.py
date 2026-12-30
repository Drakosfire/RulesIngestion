from pathlib import Path
import os
import csv
import sys
import gate
import pymupdf
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require, canonical
from evals.semantic_lifting.srd_effects.composition.foundations.components.components import (
    labels,
    align,
    apply,
    measure,
)
from collections import Counter
from semantic_lifting.gold_space import project_gold
from semantic_lifting.reviewed import digest

here = Path(__file__).resolve().parent


def spans(source):
    with pymupdf.open(source) as pdf:
        for p, page in enumerate(pdf, 1):
            for block in page.get_text("dict", flags=0)["blocks"]:
                for line in block.get("lines", ()):
                    for s in line["spans"]:
                        if s["text"].strip():
                            yield (
                                p,
                                round(s["bbox"][0]),
                                round(s["bbox"][1]),
                                s["font"],
                                round(s["size"], 1),
                                s["text"].strip(),
                            )


def run(out):
    files = {
        k: Path(os.environ[v])
        for k, v in dict(source="SRD", gold="DG", index="IDX").items()
    }
    pins = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()
        g, units = read_gold(files["gold"].read_bytes(), pins["gold"])
        roots = {
            k: r["definition_witness"]
            for k, r in g.nodes.items()
            if "definition_witness" in r
        }
        blocks = {
            k: v
            for k, v in roots.items()
            if v["family"] in ("monster", "embedded creature")
        }
        with files["index"].open() as stream:
            rows = {row["id"]: row for row in csv.DictReader(stream)}
        require(
            len(roots) == 1186 and len(rows) == 2573 and len(blocks) == 336,
            "population",
        )
        printed = labels(spans(files["source"]), blocks)
        review = gate.load(here / "review.json")
        grouped = align(g, printed, blocks, pins["source"], review)
        apply(g, grouped, review)
        original = gate.load(files["gold"])["graph"]["sources"]
        overlay = digest(canonical([pins, review, grouped]))
        raw = project_gold(
            g,
            units,
            release=original["release"],
            overlays=original["overlays"] + [overlay],
        )
        graph, _ = read_gold(raw, digest(raw))
        require(measure(graph) == grouped, "projection mismatch")
        matched = sum(len(v) == 1 for v in grouped.values())
        stats = dict(
            witnesses=len(roots),
            nodes=len(g.nodes),
            blocks=len(blocks),
            labels=len(printed),
            matched=matched,
            held=len(printed) - matched,
        )
        summary = dict(
            stats=stats,
            revision=digest(raw),
            overlay=overlay,
            sections=Counter(row["section"] for row in printed),
            empty_blocks=len(blocks.keys() - {row["owner"] for row in printed}),
            new_records=Counter(
                v["type"] for k, v in graph.nodes.items() if k not in rows
            ),
            indexed=len(graph.nodes.keys() & rows.keys()),
            outside=len(rows.keys() - graph.nodes.keys()),
            new_components=len(grouped.keys() - rows.keys()),
            linked=len(grouped),
            reviewed=len(review["anchors"]),
            corrected=len(review["corrected"]),
            assignments=digest(canonical(grouped)),
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        (out / "projection.gold").write_bytes(raw)
        return stats

    with gate.experiment(
        "h4-component-coverage",
        here / "plan.json",
        here.parent / "definitions/summary.json",
        dict(components="audited"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
