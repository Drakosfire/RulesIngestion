"""Exercise the installed ranked funding program against independent source answers."""

import os
import sys
import subprocess
from ..rank_eligibility.study import freeze as previous
from pathlib import Path
import gate
from semantic_lifting.reviewed import canonical, require

from ..rank_allowances.oracle import cases, printed
from ..rank_entry_worker.study import worker_replay

here = Path(__file__).resolve().parent
evidence = here.parent / "rank_eligibility/summary.json"


def freeze():
    return dict(previous(), windows=gate.digest(os.environ["GWP"]))


def run(out, check=False):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        out.mkdir()
        engine = Path(os.environ["E"])
        host = Path(os.environ["HPHOST"])
        reference = host / "apps/live_control_server/services/attack_bundle"
        require(
            subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=host)
            .decode()
            .strip()
            == "b737022c6c18dade53fb4024332fcca256f11f4f"
            and gate.digest(reference.parent / "attack_worker.py")
            == "625071bfab7c34921a2d0cfe775c9f53d7dd95aad9d1a06329eb8c53fd77856a",
            "host drift",
        )
        for k in ("funding", "standard", "economy"):
            require(gate.digest(reference / (k + ".json")) == pins[k], "baseline drift")
        old = gate.load(evidence)
        require(
            old["binding"] == pins["windows"] and old["funding"] == pins["ranked"],
            "link drift",
        )
        (out / "ranks.json").write_bytes(
            canonical(
                [[kind, rows] for kind, rows, _ in cases(printed(os.environ["SRD"]))]
            )
        )
        result = worker_replay(
            out,
            engine,
            out.parent / "observation-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(
                prior_program=gate.load(
                    here.parent / "rank_allowance_worker/plan.json"
                )["freeze"]["branches"]
            ),
        )
        stats = result["stats"]
        require(
            stats["prior"] == 8
            and stats["single"] == 240
            and stats["paired"] == 25080
            and stats["refused"] >= 8
            and stats["restart"] == 1,
            "coverage",
        )
        require(pins == freeze(), "input drift")
        result.update(
            readers={
                k: gate.digest(engine / "src/bin" / k)
                for k in [
                    "attacks.rs",
                    "attacks/permissions.rs",
                    "attacks/eligibility.rs",
                ]
            }
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-eligibility-worker",
        here / "plan.json",
        evidence,
        dict(eligibility="worker"),
        pins,
        construct=construct,
        check=check,
    ) as r:
        if r:
            print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
