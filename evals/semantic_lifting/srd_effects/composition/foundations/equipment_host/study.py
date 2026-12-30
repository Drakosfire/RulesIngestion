"""Replay the installed inventory bundle against the reopened common programs."""

import sys
import os
import subprocess
import json
import csv
from pathlib import Path
import gate
from semantic_lifting.common_program import compile_all
from semantic_lifting.items import release
from semantic_lifting.reviewed import canonical, require, digest
from semantic_lifting.gold_space import read_gold
from evals.semantic_lifting.srd_effects.composition.items.cases import verify
from evals.semantic_lifting.srd_effects.composition.foundations.host_coverage.study import (
    pins,
    parity,
)

here = Path(__file__).resolve().parent


def replay(worker, bundle, table):
    with subprocess.Popen(
        [worker, bundle, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as child:

        def send(x):
            child.stdin.write(canonical(dict(item=x)) + b"\n")
            child.stdin.flush()
            return json.loads(child.stdout.readline())

        proof = verify(send, table, True)
        child.stdin.close()
        require(child.wait() == 0 and len(proof) == 40, "inventory regression")
    return proof


def run(out):
    host = Path(os.environ["U"])
    bundle = Path(os.environ["AB"])
    os.environ["HI"] = os.environ["EI"]
    ref = host / "apps/live-control-ui/src/players/equipment.json"

    def freeze():
        return dict(pins(), reference=gate.digest(ref))

    frozen = freeze()

    def construct():
        out.mkdir()
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions disabled")
        require(
            bundle.resolve()
            == (host / "apps/live_control_server/services/attack_bundle").resolve(),
            "worker path",
        )
        build = out.parent / "worker"
        subprocess.run(
            [
                "cargo",
                "build",
                "--offline",
                "--locked",
                "--features",
                "controls",
                "--bin",
                "attacks",
                "--target-dir",
                str(build),
            ],
            cwd=os.environ["E"],
            check=True,
        )
        worker = build / "debug/attacks"
        graph, units = read_gold(Path(os.environ["HG"]).read_bytes(), frozen["gold"])
        parity(graph, bundle, bundle / "binding.json")
        rows, _ = compile_all(graph, units)
        table = release(graph, rows)
        require(
            canonical(table) == (bundle / "items.json").read_bytes(),
            "installed program or proof drift",
        )
        proof = replay(worker, bundle, table)
        with open(os.environ["EI"]) as file:
            entries = list(csv.DictReader(file))
        weapons, gear = (
            {r["id"] for r in entries if r["kind"] == kind}
            for kind in ("weapon", "gear")
        )
        require(
            len(weapons) == 38
            and len(gear) == 82
            and weapons | gear <= graph.nodes.keys(),
            "reference",
        )
        env = dict(
            os.environ,
            BUDDY_ATTACK_WORKER=str(worker),
            PYTHONPATH=os.pathsep.join([str(host), str(host / "src")]),
        )
        subprocess.run(
            [sys.executable, str(here / "host.py"), str(out / "results.json")],
            cwd=host,
            check=True,
            env=env,
        )
        actual = gate.load(out / "results.json")
        attacks = actual["weapons"]
        others = set(actual["restore"]) | set(actual["light"])
        require(
            weapons == attacks.keys()
            and others <= gear
            and weapons | others == table["bindings"].keys(),
            "unmatched binding",
        )
        require(freeze() == frozen, "changed inputs")
        stats = dict(
            weapons=len(weapons),
            gear=len(gear),
            modes=sum(len(v["modes"]) for v in attacks.values()),
            restorations=sum(sum(g.values()) for g in actual["restore"].values()),
            masteries=sum(bool(v["projected"]) for v in attacks.values()),
            selections=sum(len(v["domains"]) for v in attacks.values()),
            lights=len(actual["light"]),
            prior=len(proof),
        )
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    stats=stats,
                    trace=digest(canonical(proof)),
                    results=gate.digest(out / "results.json"),
                    release=digest(canonical(table)),
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-equipment-host",
        here / "plan.json",
        here.parent / "host_coverage/actual.json",
        dict(equipment="resolved"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
