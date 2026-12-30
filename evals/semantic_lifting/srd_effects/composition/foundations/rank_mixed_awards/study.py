"""Replay mixed award eligibility from the same sealed schedules and elections."""

import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import canonical, require
from ..rank_entry_worker.study import worker_replay
from ..rank_gain_history.study import compilation
from ..rank_acquisition.study import freeze as previous

here = Path(__file__).resolve().parent
host = Path(os.environ["MXHOST"])
engine = Path(os.environ["E"])


def freeze():
    return dict(
        previous(),
        acquisition_index=gate.digest(os.environ["MXI"]),
        acquisition=gate.digest(engine / "src/bin/attacks/acquisition.rs"),
        branches=gate.digest(engine / "src/bin/attacks/branches.rs"),
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        services = host / "apps/live_control_server/services"
        require(
            gate.digest(services / "attack_worker.py") == pins["adapter"],
            "adapter drift",
        )
        require(
            gate.digest(services / "attack_bundle/elections.json") == pins["elections"],
            "elections drift",
        )
        compilation(pins)
        out.mkdir()

        def readers():
            return {
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in [
                    "progression.rs",
                    "acquisition.rs",
                    "branches.rs",
                    "elections.rs",
                ]
            }

        before = readers()

        def replay(folder, shell, runner):
            return worker_replay(
                folder,
                engine,
                out.parent / "mixed-awards-engine",
                shell,
                os.environ["RCPROGRAM"],
                runner,
                dict(prior_program=pins["program"]),
            )

        old = here.parent / "rank_feat_worker"
        legacy = replay(out / "legacy", Path(os.environ["FTHOST"]), old / "host.py")
        expected = gate.load(old / "summary.json")
        require(
            legacy == {k: expected[k] for k in ["stats", "trace"]},
            "single owner regression",
        )
        result = replay(out, host, here / "host.py")
        stats = result["stats"]
        stats["prior"] = legacy["stats"]["ranks"]
        require(
            stats
            == dict(
                prior=240,
                pairs=25080,
                roots=17,
                occurrences=72,
                controls=2,
                transfer=10,
                refused=10,
            ),
            "coverage",
        )
        require(before == readers() and pins == freeze(), "release changed")
        result.update(readers=before, legacy=legacy["trace"])
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-mixed-awards",
        here / "plan.json",
        here.parent / "rank_acquisition/summary.json",
        dict(construction="mixed_awards"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
