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
from ..repeated_worker.replay import play as repeated
from ..choice_worker.replay import play as choice
from .replay import play

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["CEOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["CDI"]),
        gold=installed / "projection.gold",
        roster=Path(os.environ["CCOUT"]) / "owned_attacks.json",
        composition=f / "attack_composition/comparison.json",
        earlier=f / "choice_roster/summary.json",
        permissions=f / "owned_strikes/roles.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=root / "semantic_lifting/owned_strikes.py",
        offers=installed / "offers.json",
        reference=f / "choice_worker/summary.json",
        trial=f / "choice_worker/replay.py",
        controls=f / "conditional_hits/control.json",
        policy=f / "conditional_hits/policy.json",
        compiler=root / "semantic_lifting/common_program.py",
        conditions=root / "semantic_lifting/areas.py",
        payments=root / "semantic_lifting/repeated_offers.py",
        owner=f / "strike_roster/roster.py",
        printed_reader=f / "printed_attacks/audit.py",
        inventory=f / "components/components.py",
        projector=f / "attack_composition/audit.py",
        earlier_catalog=f / "attack_composition/summary.json",
        decisions_by_owner=f / "conditional_hit_evidence/comparison.json",
        shape=f / "conditional_hit_evidence/review.json",
        projection=f / "owned_strikes/overlay.py",
        proof=f / "owned_strikes/transfer.py",
        space=root / "semantic_lifting/gold_space.py",
    )
    for name in ("allocation", "life", "subscriptions"):
        files[name] = (
            Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle"
            / (name + ".json")
        )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "CBENGINE"), ("buddy", "FCR", "CCMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def previous(paths, roster, reverse):
    old = set(roster["previous"][0]["actions"])
    all_programs = roster["programs"]
    middle = set(roster["previous"][1]["actions"])
    bounded = set(roster["previous"][2]["actions"])
    for family, replay, keys, base in (
        ("strike_worker", scalar, old, "owned_strikes"),
        ("component_worker", typed, middle - old, "strike_components"),
        ("repeated_worker", repeated, bounded - middle, "repeated_offers"),
        ("choice_worker", choice, all_programs.keys() - bounded, "choice_offers"),
    ):
        selected = (
            all_programs
            if replay is choice
            else {k: all_programs[k] for k in sorted(bounded)}
            if replay is repeated
            else {k: all_programs[k] for k in sorted(keys)}
        )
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
                (traces if replay in (repeated, choice) else digest(canonical(traces)))
                == proof[label],
                "prior trace drift " + family + " " + label,
            )
    return len(all_programs)


def run(out):
    pins = freeze()
    prior = here.parent / "conditional_hits/summary.json"

    def construct():
        baseline = gate.load(prior)
        require(
            pins["gold"] == baseline["graph"]
            and pins["offers"] == baseline["offers"]
            and pins["catalog"] == baseline["catalog"],
            "graph release",
        )
        roster = gate.load(Path(os.environ["CCOUT"]) / "owned_attacks.json")
        require(
            gate.load(here.parent / "choice_roster/summary.json")["bundle"]
            == pins["roster"],
            "child roster",
        )
        offers = gate.load(Path(os.environ["CEOUT"]) / "offers.json")
        programs = {
            **roster["programs"],
            **{k: v["program"] for k, v in offers.items()},
        }
        locs = gate.load(here.parent / "conditional_hits/control.json")
        comparison = gate.load(
            here.parent / "conditional_hit_evidence/comparison.json"
        )["candidates"]
        first = {comparison[loc]["key"] for loc in locs}
        require(
            len(first) == 2 and first <= offers.keys() and len(offers) == 18,
            "controls",
        )
        paths = dict(
            probe=Path(os.environ["NWTARGET"]) / "debug/composition-probe",
            bundle=Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle",
        )
        worker = gate.digest(paths["probe"])
        rev = os.environ.get("PYTHONHASHSEED") == "93"
        stats, control = play(paths, programs, first, rev, comparison)
        print("Controls", dict(stats), flush=True)
        require(gate.digest(paths["probe"]) == worker, "probe changed")
        more, transfer = play(paths, programs, offers.keys() - first, rev, comparison)
        stats.update(more)
        stats.update(
            dict(
                controls=len(first),
                transfer=len(offers) - len(first),
                preserved=previous(paths, roster, rev),
            )
        )
        require(gate.digest(paths["probe"]) == worker, "probe changed")
        require(
            stats["preserved"] == 327 and stats["accepted"] + stats["excluded"] == 108,
            "scope",
        )
        summary = dict(
            stats=dict(stats),
            controls=control,
            transfer=transfer,
            offers=pins["offers"],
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
        "h4-conditional-hit-worker",
        here / "plan.json",
        prior,
        dict(resolution="conditional"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
