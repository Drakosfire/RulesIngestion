"""Exercise a frozen engine and compare all earlier standalone traces."""

from pathlib import Path
import gate
import os
import subprocess
import sys
from hashlib import sha256
from semantic_lifting.reviewed import canonical, digest, require
from ..strike_worker.replay import play as scalar
from ..component_worker.replay import play as typed
from .replay import play

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["MQOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["MQI"]),
        gold=installed / "projection.gold",
        parents=installed / "parents.json",
        roster=Path(os.environ["MVOUT"]) / "owned_attacks.json",
        policy=f / "repeated_offers/policy.json",
        trial=f / "component_worker/replay.py",
        controls=f / "repeated_offers/control.json",
        reference=f / "component_worker/summary.json",
        repeated=root / "semantic_lifting/repeated_offers.py",
        composition=f / "attack_composition/comparison.json",
        earlier=f / "component_roster/summary.json",
        permissions=f / "owned_strikes/roles.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=root / "semantic_lifting/owned_strikes.py",
        compiler=root / "semantic_lifting/common_program.py",
        space=root / "semantic_lifting/gold_space.py",
    )
    for name in ("allocation", "life", "subscriptions"):
        files[name] = (
            Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle"
            / (name + ".json")
        )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "MTENGINE"), ("buddy", "FCR", "MVMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def previous(paths, roster, reverse):
    old = set(roster["previous"][0]["actions"])
    all_programs = roster["programs"]
    for family, replay, keys, base in (
        ("strike_worker", scalar, old, "owned_strikes"),
        ("component_worker", typed, all_programs.keys() - old, "strike_components"),
    ):
        selected = {k: all_programs[k] for k in sorted(keys)}
        proof = gate.load(here.parent / family / "summary.json")
        positions = gate.load(here.parent / base / "control.json")
        first = {
            k
            for card in roster["actors"].values()
            for k, v in card["actions"].items()
            if v["at"] in positions
        }
        require(len(first) == 2 and first <= keys, "original controls")
        for label, group in (("controls", first), ("transfer", keys - first)):
            _, traces = replay(paths, selected, group, reverse)
            require(
                digest(canonical(traces)) == proof[label],
                "prior trace drift " + family + " " + label,
            )
    return len(all_programs)


def run(out):
    pins = freeze()
    prior = here.parent / "repeated_offers/summary.json"

    def construct():
        baseline = gate.load(prior)
        require(
            pins["gold"] == baseline["graph"]
            and pins["parents"] == baseline["parents"]
            and pins["catalog"] == baseline["catalog"],
            "graph release",
        )
        roster = gate.load(Path(os.environ["MVOUT"]) / "owned_attacks.json")
        require(
            gate.load(here.parent / "component_roster/summary.json")["bundle"]
            == pins["roster"],
            "child roster",
        )
        parents = gate.load(Path(os.environ["MQOUT"]) / "parents.json")
        programs = {
            **roster["programs"],
            **{k: v["program"] for k, v in parents.items()},
        }
        locs = gate.load(here.parent / "repeated_offers/control.json")
        comparison = gate.load(here.parent / "attack_composition/comparison.json")[
            "sequences"
        ]
        first = {comparison[loc]["key"] for loc in locs}
        require(
            len(first) == 2 and first <= parents.keys() and len(parents) == 48,
            "controls",
        )
        paths = dict(
            probe=Path(os.environ["NWTARGET"]) / "debug/composition-probe",
            bundle=Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle",
        )
        worker = gate.digest(paths["probe"])
        rev = os.environ.get("PYTHONHASHSEED") == "93"
        stats, control = play(paths, programs, first, rev)
        print("Controls", dict(stats), flush=True)
        require(gate.digest(paths["probe"]) == worker, "probe changed")
        more, transfer = play(paths, programs, parents.keys() - first, rev)
        stats.update(more)
        stats.update(
            dict(
                controls=len(first),
                transfer=len(parents) - len(first),
                individual=previous(paths, roster, rev),
            )
        )
        require(gate.digest(paths["probe"]) == worker, "probe changed")
        summary = dict(
            stats=dict(stats),
            controls=control,
            transfer=transfer,
            parents=pins["parents"],
            catalog=pins["catalog"],
            inputs={
                k: gate.digest(here / k) for k in ("study.py", "replay.py", "plan.json")
            },
        )
        out.mkdir()
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        (out / "worker.sha256").write_text(worker + "\n")
        return dict(stats)

    with gate.experiment(
        "h4-repeated-worker",
        here / "plan.json",
        prior,
        dict(resolution="bounded"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
