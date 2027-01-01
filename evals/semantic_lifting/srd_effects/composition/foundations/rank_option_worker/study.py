"""Preserve earlier worker traces while qualifying actual selections and checks."""

from pathlib import Path
import os
import sys
import shutil
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_option_contributions import compile_contributions
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_option_contributions.study import freeze as baseline
from ..rank_mastery_worker.study import readers as earlier, engine, host
from ..rank_entry_worker.study import worker_replay
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
original = Path(os.environ["GMTRACE"])


def freeze():
    return dict(
        baseline(),
        option_program=gate.digest(os.environ["OCPROGRAM"]),
        option_compiler=gate.digest("semantic_lifting/rank_option_contributions.py"),
        mastery_observed=gate.digest(original / "observed.json"),
        mastery_host=gate.digest(here.parent / "rank_mastery_worker/host.py"),
        earned_reader=gate.digest(engine / "src/bin/attacks/alternatives.rs"),
    )


def readers():
    return earlier() | {
        k: gate.digest(engine / "src/bin" / k)
        for k in [
            "attacks/option_contributions.rs",
            "attacks/revisions.rs",
            "attacks/selection.rs",
            "attacks/skills.rs",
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
            "frozen host",
        )
        before = readers()
        g, u = read_gold(Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"])
        require(
            digest(canonical(compile_contributions(g, u)))
            == pins["option_program"]
            == gate.load(here.parent / "rank_option_contributions/summary.json")[
                "program"
            ],
            "option drift",
        )
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        out.mkdir()
        for name in ("book.json", "expected.json", "oracle.json", "mastery.json"):
            shutil.copyfile(original / name, out / name)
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
            prior == gate.load(original / "observed.json"),
            "earlier observations changed",
        )
        stats = result["stats"]
        stats.update(prior=len(rows))
        require(
            stats
            == dict(
                prior=174, ranks=40, members=360, checks=1240, pairs=190, refused=244
            ),
            stats,
        )
        require(before == readers() and pins == freeze(), "input drift")
        result.update(legacy=prior["trace"], readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-option-worker",
        here / "plan.json",
        here.parent / "rank_option_contributions/summary.json",
        dict(construction="option_worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
