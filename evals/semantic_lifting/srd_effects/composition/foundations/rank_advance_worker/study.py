"""Compare the installed worker against independent award and candidate expectations."""

import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import require, canonical
from ..rank_entry_worker.study import worker_replay
from ..rank_advances.study import freeze as previous

here = Path(__file__).resolve().parent
host = Path(os.environ["AXHOST"])


def freeze():
    return dict(
        previous(),
        compiled=gate.digest(os.environ["AXPROGRAM"]),
        adapter=gate.digest(
            host / "apps/live_control_server/services/attack_worker.py"
        ),
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        require(
            gate.digest(
                host / "apps/live_control_server/services/attack_bundle/elections.json"
            )
            == pins["elections"],
            "election drift",
        )
        out.mkdir()
        engine = Path(os.environ["E"])
        result = worker_replay(
            out,
            engine,
            out.parent / "advance-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        require(
            stats["prior"] == 5
            and stats["ranks"] == 240
            and stats["fixed"] == 2
            and stats["selectable"] == 9
            and stats["transfer"] == 9
            and stats["ordering"] >= 2
            and stats["refused"] >= 12,
            "coverage",
        )
        require(pins == freeze(), "input drift")
        result["readers"] = {
            k: gate.digest(engine / "src/bin" / k)
            for k in [
                "attacks.rs",
                "attacks/progression.rs",
                "attacks/branches.rs",
                "attacks/grants.rs",
                "attacks/elections.rs",
                "attacks/advances.rs",
                "attacks/scores.rs",
            ]
        }
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-advance-worker",
        here / "plan.json",
        here.parent / "rank_advances/summary.json",
        dict(construction="worker"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
