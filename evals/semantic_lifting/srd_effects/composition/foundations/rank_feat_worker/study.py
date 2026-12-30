"""Compare the installed worker against independent award and candidate expectations."""

import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import require, canonical
from ..rank_entry_worker.study import worker_replay
from ..rank_feat_choices.study import freeze as previous

here = Path(__file__).resolve().parent
host = Path(os.environ["FTHOST"])


def freeze():
    return dict(
        previous(),
        compiled=gate.digest(os.environ["FTPROGRAM"]),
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
                host
                / "apps/live_control_server/services/attack_bundle/training_grants.json"
            )
            == pins["grants"],
            "grant drift",
        )
        out.mkdir()
        engine = Path(os.environ["E"])
        result = worker_replay(
            out,
            engine,
            out.parent / "feat-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        require(
            stats["prior"] == 4
            and stats["ranks"] == 240
            and stats["awards"] == 72
            and stats["transfer"] == 11
            and stats["candidates"] == 17
            and stats["variants"] == 3
            and stats["unknown"] > 0
            and stats["refused"] >= 20,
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
            ]
        }
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-feat-worker",
        here / "plan.json",
        here.parent / "rank_feat_choices/summary.json",
        dict(construction="worker"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
