"""Run only inside the registered source comparison."""

import csv
import os
from pathlib import Path
import sys
import zipfile
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, require
from containment import check_release, comparison

here = Path(__file__).resolve().parent


def run(out):
    files = {
        k: Path(os.environ[v])
        for k, v in dict(
            reference="ARCH", claims="CLAIMS", gold="SG", index="SI"
        ).items()
    }
    pins = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()
        report = gate.load(files["claims"])
        with zipfile.ZipFile(files["reference"]) as archive:
            stats, dispositions = check_release(archive, report)
        graph, units = read_gold(files["gold"].read_bytes(), pins["gold"])
        with files["index"].open() as stream:
            rows = list(csv.DictReader(stream))
        require(
            {r["id"] for r in rows if r["graph_record"]} == graph.nodes.keys(),
            "catalog coverage",
        )
        stats["indexed"] = len(graph.nodes)
        counts, summary, support, gaps = comparison(report, graph, units)
        require(len(rows) == len({r["id"] for r in rows}), "catalog duplicate")
        stats.update(counts)
        (out / "diff.json").write_bytes(canonical(gaps))
        (out / "support.json").write_bytes(canonical(support))
        (out / "summary.json").write_bytes(
            canonical(dict(stats=stats, dispositions=dispositions, **summary)) + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-source-containment",
        here / "plan.json",
        here.parent / "class_features/summary.json",
        dict(claims="reviewed"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
