"""Replay anchored decision groups in the shared worker, preserving the earlier traces."""

from pathlib import Path
import os
import shutil
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_alternatives import compile_alternatives
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_alternatives.study import freeze as baseline
from ..rank_entry_worker.study import worker_replay
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
engine = Path(os.environ["E"])
previous = Path(os.environ["FCOLD"])
host = Path(os.environ["LRHOST"])


def freeze():
    # Retain the named historical worker as the before measurement.
    pins = baseline()
    for key, name in [
        ("rank_reader", "attacks/progression.rs"),
        ("dispatcher", "attacks.rs"),
    ]:
        pins[key] = digest(
            subprocess.check_output(
                [
                    "git",
                    "show",
                    "522efef12ce3f5fca21e6add8d7398ad38688e6d:src/bin/" + name,
                ],
                cwd=engine,
            )
        )
    return dict(
        pins,
        alternative_compiler=gate.digest("semantic_lifting/rank_alternatives.py"),
        alternative_program=gate.digest(os.environ["FCPROGRAM"]),
        prior_book_inputs=gate.digest(previous / "book.json"),
        prior_grant_inputs=gate.digest(previous / "expected.json"),
        prior_book_trace=gate.digest(previous / "observed.json"),
        prior_host=gate.digest(here.parent / "rank_collection_worker/host.py"),
    )


def readers():
    return {
        k: gate.digest(engine / "src/bin" / k)
        for k in [
            "attacks.rs",
            "attacks/progression.rs",
            "attacks/branches.rs",
            "attacks/alternatives.rs",
        ]
    }


def run(out):
    pins = freeze()

    def construct():
        require(
            __debug__
            and not os.getenv("PYTHONOPTIMIZE")
            and gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["adapter"],
            "adapter",
        )
        before = readers()
        g, u = read_gold(Path(os.environ["BKG"]).read_bytes(), pins["collection_graph"])
        compiled = compile_alternatives(g, u)
        require(
            digest(canonical(compiled)) == pins["alternative_program"]
            and compiled["ports"]["alternatives"]["progression"]
            == pins["program"]
            == gate.digest(os.environ["RCPROGRAM"]),
            "program drift",
        )
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        out.mkdir()
        for name in ("expected.json", "book.json"):
            shutil.copyfile(previous / name, out / name)
        result = worker_replay(
            out,
            engine,
            out.parent / "mixed-history-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        prior = result.pop("legacy")
        require(prior == gate.load(previous / "observed.json"), "collection drift")
        stats = result["stats"]
        stats.update(prior=len(rows))
        require(
            stats["ranks"] == 240
            and stats["pairs"] == 25080
            and stats["prior"] == 174
            and stats["invalid"] == 37
            and stats["single"] == 288
            and stats["mixed"] == 11988
            and stats["qualified"]
            and stats["pending"],
            ("coverage", stats),
        )
        require(before == readers() and pins == freeze(), "reader drift")
        result.update(legacy=prior["trace"], readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-alternative-worker",
        here / "plan.json",
        here.parent / "rank_alternatives/summary.json",
        dict(construction="alternative_worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
