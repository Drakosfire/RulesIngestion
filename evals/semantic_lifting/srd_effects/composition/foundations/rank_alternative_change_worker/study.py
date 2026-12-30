"""Compare complete observed choices at witnessed events under one earned schedule."""

from pathlib import Path
import os
import shutil
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_alternatives import compile_alternatives
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_alternative_changes.study import freeze as baseline, readers
from ..rank_entry_worker.study import worker_replay
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
engine = Path(os.environ["E"])
previous = Path(os.environ["FCOLD"])
host = Path(os.environ["LRHOST"])


def freeze():
    pins = baseline()
    for key, name in [
        ("alternative_rank", "attacks/progression.rs"),
        ("alternative_dispatcher", "attacks.rs"),
        ("alternative_reader", "attacks/alternatives.rs"),
    ]:
        pins[key] = digest(
            subprocess.check_output(
                ["git", "show", "bddde69:src/bin/" + name], cwd=engine
            )
        )
    return dict(
        pins,
        window_program=gate.digest(os.environ["HTPROGRAM"]),
        window_compiler=gate.digest("semantic_lifting/rank_alternatives.py"),
        prior_choice_host=gate.digest(here.parent / "rank_alternative_worker/host.py"),
        prior_choice_trace=gate.digest(Path(os.environ["HTOLD"]) / "observed.json"),
    )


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
            digest(canonical(compiled)) == pins["window_program"]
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
        require(
            prior == gate.load(Path(os.environ["HTOLD"]) / "observed.json"),
            "earlier choice drift",
        )
        stats = result["stats"]
        stats.update(prior=len(rows))
        require(
            stats["ranks"] == 20
            and stats["mixed"] == 4180
            and stats["prior"] == 174
            and stats["events"] == 2
            and stats["single"] == 140
            and stats["control"] == 184
            and stats["transfer"] == 168
            and stats["both"] == 112
            and stats["refused"] >= 500,
            ("coverage", stats),
        )
        require(before == readers() and pins == freeze(), "reader drift")
        result.update(legacy=prior["trace"], readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-alternative-change-worker",
        here / "plan.json",
        here.parent / "rank_alternative_changes/summary.json",
        dict(construction="alternative_change_worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
