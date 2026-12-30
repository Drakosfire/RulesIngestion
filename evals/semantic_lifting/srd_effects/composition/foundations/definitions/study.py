"""Run the registered source audit. Keep all raw output private."""

import csv
import os
import sys
from collections import Counter
from pathlib import Path

import gate
import pymupdf
from semantic_lifting.actor_binding import compile_bindings
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.source import (
    inventory,
)
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.qualify import (
    compare,
)
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.projection import (
    enrich,
    measure,
    ownership,
    resolve,
)


here = Path(__file__).resolve().parent


def surface(path):
    spans = []
    with pymupdf.open(path) as pdf:
        toc = pdf.get_toc()
        for i, page in enumerate(pdf, 1):
            for block in page.get_text("dict", flags=0)["blocks"]:
                for line in block.get("lines", ()):
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if text:
                            spans.append(
                                (
                                    i,
                                    round(span["bbox"][0]),
                                    round(span["bbox"][1]),
                                    span["font"],
                                    round(span["size"], 1),
                                    text,
                                )
                            )
    return inventory(spans, toc)


def parity(graph, folder, pin):
    proof = gate.load(pin)
    expected = proof.pop("pins")
    proof.pop("gold")
    bundle = {}
    for name, sha in expected.items():
        path = folder / (name + ".json")
        require(gate.digest(path) == sha, "worker input changed")
        bundle[name] = gate.load(path)
    require(compile_bindings(graph, bundle) == proof, "worker binding drift")


def run(out):
    e = os.environ
    files = dict(
        source=Path(e["SRD"]),
        gold=Path(e["RELEASE"]),
        index=Path(e["BASELINE"]),
        sample=here.parent / "binding/receipt.json",
        binding=Path(e["AB"]) / "binding.json",
    )
    pins = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()
        raw = files["gold"].read_bytes()
        g, units = read_gold(raw, pins["gold"])
        with files["index"].open() as stream:
            rows = list(csv.DictReader(stream))
        by, levels = surface(files["source"])
        review = gate.load(here / "review.json")
        hits, cites = compare(g, rows, by, levels, review["guidance"])
        roots = resolve(hits, review)
        owners = ownership(rows, roots, review)
        enrich(g, roots, owners, levels, cites, pins["source"])
        original = gate.load(files["gold"])["graph"]["sources"]
        overlay = digest(canonical([pins["source"], pins["index"], review]))
        release = project_gold(
            g,
            units,
            release=original["release"],
            overlays=original["overlays"] + [overlay],
        )
        graph, _ = read_gold(release, digest(release))
        families, members = measure(graph)
        require(
            members == owners and families == {k: v[0] for k, v in roots.items()},
            "round trip",
        )
        parity(graph, files["binding"].parent, files["binding"])
        stats = dict(
            actors=len(gate.load(files["sample"])["actors"]),
            prior=len(rows),
            evidence=len(members),
            owners=len(set(v[0] for v in members.values())),
            witnesses=len(families),
            existing=len(families.keys() & {r["id"] for r in rows}),
            multihit=sum(len(v) > 1 for v in hits.values()),
            unmatched=sum(not v for v in hits.values()),
            progressions=sum(map(len, levels.values())),
            blank=sum(not row["owner"] for row in rows if row["id"] in members),
        )
        require(
            (stats["prior"], stats["evidence"], stats["actors"]) == (1875, 1292, 12),
            "baseline",
        )
        (out / "projection.gold").write_bytes(release)
        summary = dict(
            stats=stats,
            population=Counter(families.values()),
            assignment=Counter(v[1] for v in members.values()),
            assignments=digest(canonical(members)),
            revision=digest(release),
            anchors=overlay,
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-definition-coverage",
        here / "plan.json",
        here.parent / "binding/README.md",
        dict(population="reconciled"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
