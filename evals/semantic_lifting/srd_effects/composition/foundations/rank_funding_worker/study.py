"""Exercise the installed ranked funding program against independent source answers."""

import os
import sys
import subprocess
from hashlib import sha256
from pathlib import Path
import gate
from semantic_lifting.reviewed import canonical, require
from ..rank_funding.study import freeze as previous
from ..rank_allowances.oracle import cases, printed
from ..rank_entry_worker.study import worker_replay

here = Path(__file__).resolve().parent
evidence = here.parent / "rank_funding/summary.json"


def freeze():
    engine = os.environ["E"]
    parent = "bb0b3638b04c7b5891af0e5f23e2777346667c58"
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", parent, "HEAD"], cwd=engine, check=True
    )
    return dict(
        previous(),
        engine_parent=sha256(
            subprocess.check_output(["git", "rev-parse", parent], cwd=engine)
        ).hexdigest(),
        ranked=gate.digest(os.environ["RFPROFILE"]),
    )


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
            old["progression"] == pins["program"] and old["funding"] == pins["ranked"],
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
            result["trace"] == old["trace"]
            and stats["prior"] == 8
            and stats["controls"] == 40
            and stats["transfer"] == 60
            and stats["bounded"] == 200
            and stats["depleted"] == 100
            and stats["recovered"] == 160
            and stats["single"] == 240
            and stats["paired"] == 25080
            and stats["rejected"] == 15
            and stats["restart"] == 1,
            "coverage",
        )
        require(pins == freeze(), "input drift")
        root = Path("src/lifecycle/subscriptions/life/composition/economy")
        result.update(
            readers={
                str(p): gate.digest(engine / p)
                for p in (
                    root / "funding.rs",
                    root / "funding/ranked.rs",
                    Path("src/bin/attacks.rs"),
                    Path("src/bin/attacks/progression.rs"),
                    Path("src/bin/attacks/permissions.rs"),
                )
            }
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-funding-worker",
        here / "plan.json",
        evidence,
        dict(quantities="worker"),
        pins,
        construct=construct,
        check=check,
    ) as r:
        if r:
            print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
