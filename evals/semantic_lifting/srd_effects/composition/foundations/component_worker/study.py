"""Compare typed settlement and verify complete prior attack trace parity."""

import csv
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import gate
from semantic_lifting.reviewed import canonical, digest, require
from ..strike_worker.replay import play as scalar
from .replay import play

here = Path(__file__).resolve().parent


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["F"]
    root = Path(os.environ["MXPROOF"])
    b = Path(os.environ["FCR"]) / "apps/live_control_server/services/attack_bundle"
    files = dict(
        catalog=Path(os.environ["MXWBASE"]),
        profiles=root / "profiles.json",
        gold=root / "projection.gold",
        roster=Path(os.environ["NJOUT"]) / "owned_attacks.json",
        controls=f / "strike_components/control.json",
        compiler=r / "semantic_lifting/common_program.py",
        reader=r / "semantic_lifting/owned_strikes.py",
        prior=f / "strike_worker/summary.json",
        scalar_replay=f / "strike_worker/replay.py",
        batch=r / "scripts/common_replay.py",
    )
    for name in ("allocation", "life", "subscriptions"):
        files[name] = b / (name + ".json")
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (
        ("engine_parent", "E", "NJENGINE"),
        ("buddy", "FCR", "MXBUD"),
    ):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "strike_components/summary.json"

    def construct():
        out.mkdir()
        baseline = gate.load(prior)
        require(
            pins["profiles"] == baseline["profiles"]
            and pins["gold"] == baseline["graph"],
            "source drift",
        )
        root = Path(os.environ["MXPROOF"])
        with open(os.environ["MXWBASE"]) as stream:
            rows = {
                r["id"]: r
                for r in csv.DictReader(stream)
                if r["related_capability"].startswith("printed attack ")
            }
        programs = {
            k: v["program"] for k, v in gate.load(root / "profiles.json").items()
        }
        old = gate.load(Path(os.environ["NJOUT"]) / "owned_attacks.json")
        existing = old["programs"]
        require(
            len(rows) == 429
            and len(programs) == 96
            and len(existing) == 169
            and programs.keys()
            == {
                k
                for k, r in rows.items()
                if " | typed hit / compiled " in r["related_capability"]
            }
            and existing.keys()
            == {
                k
                for k, r in rows.items()
                if " | Combat service hit," in r["related_capability"]
            },
            "catalog mismatch",
        )
        locs = gate.load(here.parent / "strike_components/control.json")
        controls = {
            k for k in programs if rows[k]["printed_components"].split()[0] in locs
        }
        require(len(controls) == 2, "controls")
        paths = dict(
            probe=Path(os.environ["NWTARGET"]) / "debug/composition-probe",
            bundle=Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle",
        )
        worker = gate.digest(paths["probe"])
        reverse = os.environ.get("PYTHONHASHSEED") == "93"
        stats, control = play(paths, programs, controls, reverse)
        require(worker == gate.digest(paths["probe"]), "changed controls")
        print("Controls", dict(stats), flush=True)
        more, transfer = play(paths, programs, programs.keys() - controls, reverse)
        stats.update(more)
        proof = gate.load(here.parent / "strike_worker/summary.json")
        previous = gate.load(here.parent / "owned_strikes/control.json")
        first = {
            k
            for card in old["actors"].values()
            for k, v in card["actions"].items()
            if v["at"] in previous
        }
        require(len(first) == 2, "prior controls")
        for label, keys in (("controls", first), ("transfer", existing.keys() - first)):
            _, traces = scalar(paths, existing, keys, reverse)
            require(
                digest(canonical(traces)) == proof[label], "prior trace drift " + label
            )
        require(worker == gate.digest(paths["probe"]), "worker changed")
        stats.update(
            dict(
                prior=len(existing),
                compiled=len(programs),
                owners=len({rows[k]["component_owner"] for k in programs}),
                controls=len(controls),
                transfer=len(programs) - len(controls),
                held=len(rows) - len(existing) - len(programs),
            )
        )
        require(
            stats["paid"] == stats["replayed"] == stats["refused"] == 8 * len(programs),
            "case drift",
        )
        summary = dict(
            stats=stats,
            catalog=pins["catalog"],
            profiles=pins["profiles"],
            controls=digest(canonical(control)),
            transfer=digest(canonical(transfer)),
            inputs={
                k: gate.digest(here / k) for k in ("study.py", "replay.py", "plan.json")
            },
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        (out / "worker.sha256").write_text(worker + "\n")
        return dict(stats)

    with gate.experiment(
        "h4-component-worker",
        here / "plan.json",
        prior,
        dict(hit="settled"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
