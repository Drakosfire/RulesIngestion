"""Run every reviewed generation domain through the pinned Buddy pipe."""

from pathlib import Path
import os
import sys
import gate
from semantic_lifting.reviewed import canonical, require
from semantic_lifting.gold_space import read_gold
from semantic_lifting.first_level import AXES, Space
from ..rank_scores.study import freeze as previous
from ..rank_entry_worker.study import worker_replay

here = Path(__file__).resolve().parent
host = Path(os.environ["SXHOST"])


def freeze():
    return dict(
        previous(),
        compiled=gate.digest(os.environ["SXPROGRAM"]),
        adapter=gate.digest(
            host / "apps/live_control_server/services/attack_worker.py"
        ),
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        out.mkdir()
        raw = Path(os.environ["SXG"]).read_bytes()
        g, _ = read_gold(raw, pins["gold"])
        space = Space(g.nodes)
        inp = dict(
            keys=[k.lower() for k in AXES],
            increments={
                key: space.boosts[label] for label, key in space.origins.items()
            },
            fixed=space.scores.array,
            costs={str(k): v for k, v in space.scores.costs.items()},
            budget=space.scores.budget,
        )
        (out / "reference.json").write_bytes(canonical(inp))
        engine = Path(os.environ["E"])
        result = worker_replay(
            out,
            engine,
            out.parent / "score-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        require(
            stats["prior"] == 1
            and stats["array"] == 720 * 28
            and stats["points"] == 262144
            and stats["affordable"] == 191587
            and stats["rolls"] == 1296
            and stats["adjustments"] == 28
            and stats["refused"] >= 13
            and stats["transfer"] == 3,
            "coverage",
        )
        require(pins == freeze(), "input drift")
        result["readers"] = {
            k: gate.digest(engine / "src/bin" / k)
            for k in [
                "attacks.rs",
                "attacks/progression.rs",
                "attacks/training.rs",
                "attacks/scores.rs",
            ]
        }
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-score-worker",
        here / "plan.json",
        here.parent / "rank_scores/summary.json",
        dict(construction="worker"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
