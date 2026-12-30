"""Reopen the reviewed graph after a strictly additive locator repair."""

import csv
from functools import lru_cache
import os
from pathlib import Path
import subprocess
import sys
import zipfile
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require
from evals.semantic_lifting.srd_effects.composition.foundations.source_scope.containment import (
    comparison,
    check_release,
)
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.study import (
    parity,
)
from recover import resolve

here = Path(__file__).resolve().parent


def run(out):
    files = {
        k: Path(os.environ[v])
        for k, v in dict(
            reference="ARCH", claims="CLAIMS", gold="SG", index="SI", source="SRD"
        ).items()
    }
    files.update(
        binding=Path(os.environ["AB"]) / "binding.json",
        sample=here.parent / "binding/receipt.json",
    )
    pins = {k: gate.digest(v) for k, v in files.items()}
    baseline = here.parent / "source_scope/summary.json"

    @lru_cache(maxsize=None)
    def read(page):
        return subprocess.run(
            [
                "pdftotext",
                "-f",
                str(page),
                "-l",
                str(page),
                "-raw",
                str(files["source"]),
                "-",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def construct():
        out.mkdir()
        report = gate.load(files["claims"])
        with zipfile.ZipFile(files["reference"]) as z:
            check_release(z, report)
        old = files["gold"].read_bytes()
        graph, units = read_gold(old, pins["gold"])
        counts, summary, support, delta = comparison(report, graph, units)
        prior = gate.load(baseline)
        require(
            all(prior[k] == v for k, v in summary.items())
            and pins["source"] == report["source"]["sha256"],
            "reference drift",
        )
        validated, staged = resolve(graph, report, support, read)
        with files["index"].open() as stream:
            index = {r["id"]: r for r in csv.DictReader(stream)}
        require(all(e["subject"] in index for e in staged), "unindexed locator")
        n = len(graph.edges)
        graph.edges.extend(staged)
        original = gate.load(files["gold"])["graph"]["sources"]
        overlay = digest(canonical([pins, staged]))
        release = project_gold(
            graph,
            units,
            release=original["release"],
            overlays=original["overlays"] + [overlay],
        )
        updated, u = read_gold(release, digest(release))
        require(updated.edges[n:] == staged, "unexpected change")
        _, result, remaining, _ = comparison(report, updated, u)
        require(
            result["support"] == {"locator": validated, "different subject": 2},
            "unreconciled locator",
        )
        parity(updated, files["binding"].parent, files["binding"])
        updated.edges = updated.edges[:n]
        require(
            project_gold(
                updated, u, release=original["release"], overlays=original["overlays"]
            )
            == old,
            "historical drift",
        )
        stats = dict(
            restored=len(staged),
            validated=validated,
            witnesses=counts["witnesses"],
            actors=len(gate.load(files["sample"])["actors"]),
        )
        (out / "projection.gold").write_bytes(release)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    stats=stats,
                    revision=digest(release),
                    overlay=overlay,
                    prior=pins["gold"],
                    support=result["support"],
                    restored_hash=digest(canonical(staged)),
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-source-locators",
        here / "plan.json",
        baseline,
        dict(locators="verified"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
