"""Replay the printed starting choices and compare against the installed Buddy pipe."""

import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import require, canonical
from semantic_lifting.gold_space import read_gold
from ..rank_skill_worker.study import reference
from semantic_lifting.first_level import Space
from ..rank_entry_worker.study import worker_replay
from ..rank_grant_choices.study import freeze as previous

here = Path(__file__).resolve().parent
host = Path(os.environ["GKHOST"])


def freeze():
    return dict(
        previous(),
        compiled=gate.digest(os.environ["GKPROGRAM"]),
        adapter=gate.digest(
            host / "apps/live_control_server/services/attack_worker.py"
        ),
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        out.mkdir()
        raw = Path(os.environ["GKG"]).read_bytes()
        g, _ = read_gold(raw, pins["gold"])
        (out / "reference.json").write_bytes(
            canonical(dict(reference(g), tools=Space(g.nodes).tools))
        )
        engine = Path(os.environ["E"])
        result = worker_replay(
            out,
            engine,
            out.parent / "grant-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        require(
            stats["prior"] == 3
            and stats["choices"] == 26235
            and stats["overlaps"] > 0
            and stats["transfer"] == 8
            and stats["awards"] == 12
            and stats["ranks"] == 240
            and stats["mixed"] == 17649
            and stats["refused"] >= 20,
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
                "attacks/skills.rs",
                "attacks/grants.rs",
            ]
        }
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-grant-worker",
        here / "plan.json",
        here.parent / "rank_grant_choices/summary.json",
        dict(construction="worker"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
