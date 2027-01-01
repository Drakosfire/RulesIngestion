"""Replay reviewed profiles through the pinned common composition probe."""

import os
import csv
import subprocess
import sys
import gate
from hashlib import sha256
from pathlib import Path
from semantic_lifting.reviewed import canonical, digest, require
from .replay import play

here = Path(__file__).resolve().parent


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["NSF"]
    a = Path(os.environ["NWPROOF"])
    b = Path(os.environ["FCR"]) / "apps/live_control_server/services/attack_bundle"
    files = dict(
        catalog=Path(os.environ["NWI"]),
        profiles=a / "profiles.json",
        gold=a / "projection.gold",
        compiler=r / "semantic_lifting/common_program.py",
        reader=r / "semantic_lifting/owned_strikes.py",
        controls=f / "control.json",
        roles=f / "roles.json",
        review=f / "transfer.json",
        scope=f / "limits.json",
    )
    for k in ("allocation", "life", "subscriptions"):
        files[k] = b / (k + ".json")
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (
        ("engine_parent", "E", "PBENGINE"),
        ("buddy", "FCR", "NSBUD"),
    ):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "owned_strikes/summary.json"

    def construct():
        out.mkdir()
        root = Path(os.environ["NWPROOF"])
        require(
            gate.digest(root / "summary.json") == gate.digest(prior),
            "baseline mismatch",
        )
        baseline = gate.load(prior)
        require(pins["gold"] == baseline["graph"], "gold drift")
        with open(os.environ["NWI"]) as stream:
            rows = {r["id"]: r for r in csv.DictReader(stream)}
        programs = {
            k: v["program"] for k, v in gate.load(root / "profiles.json").items()
        }
        require(
            {k: digest(canonical(v)) for k, v in programs.items()}
            == baseline["programs"],
            "different program",
        )
        require(
            all(
                rows[k]["related_capability"].endswith("compiled only " + v)
                for k, v in baseline["programs"].items()
            ),
            "catalog drift",
        )
        locs = gate.load(here.parent / "owned_strikes/control.json")
        controls = {
            k for k in programs if rows[k]["printed_components"].split()[0] in locs
        }
        outside = {
            k
            for k, v in rows.items()
            if v["related_capability"].startswith("printed attack ")
        } - programs.keys()
        require(
            len(programs) == 169 and len(controls) == 2 and len(outside) == 260,
            "population",
        )
        paths = dict(
            probe=Path(os.environ["NWTARGET"]) / "debug/composition-probe",
            bundle=Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle",
        )
        worker = gate.digest(paths["probe"])
        reverse = os.environ.get("PYTHONHASHSEED") == "93"
        stats, control = play(paths, programs, controls, reverse)
        require(worker == gate.digest(paths["probe"]), "control changed")
        transferred, traces = play(paths, programs, programs.keys() - controls, reverse)
        require(worker == gate.digest(paths["probe"]), "worker changed")
        stats.update(transferred)
        modes = sum(
            len(v["ports"]["offer"]["profile"]["distances"]) for v in programs.values()
        )
        stats.update(
            dict(
                compiled=len(programs),
                owners=len({rows[k]["component_owner"] for k in programs}),
                modes=modes,
                withheld=len(outside),
                transfer=len(programs) - len(controls),
                controls=len(controls),
            )
        )
        require(stats["zero_cases"] == stats["resisted"] == modes == 181, "coverage")
        code = {
            k: gate.digest(here / k) for k in ("study.py", "replay.py", "plan.json")
        }
        summary = dict(
            stats=stats,
            catalog=pins["catalog"],
            inputs=code,
            profiles=pins["profiles"],
            controls=digest(canonical(control)),
            transfer=digest(canonical(traces)),
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        (out / "worker.sha256").write_text(worker + "\n")
        return dict(stats)

    with gate.experiment(
        "h4-strike-worker",
        here / "plan.json",
        prior,
        dict(profiles="resolved"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
