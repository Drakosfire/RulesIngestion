"""Install proven parent offers and verify the first subject-bearing predecessor."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
from copy import deepcopy

import gate
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..choice_roster.study import history, install, install_repeat
from ..components.components import location
from .verify_install import verify

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    files = dict(
        gold=Path(os.environ["SEQ"]) / "projection.gold",
        roster=Path(os.environ["CIROOT"]) / "owned_attacks.json",
        controls=f / "posture_sequences/control.json",
        programs=f / "posture_sequences/summary.json",
        replay=f / "posture_sequence_worker/replay.py",
        worker=Path(os.environ["PROBE"]).with_name("attacks"),
        owner=f / "strike_roster/roster.py",
        repeated=f / "repeated_roster/study.py",
        choices=f / "choice_roster/study.py",
        targets=f / "roster_target_facts/summary.json",
        catalog=f.parent.parent / "catalog.csv",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for k, repo, ref in (
        ("compiler", "R", "HEAD:semantic_lifting"),
        ("engine", "E", os.environ["CIENG"] + "^{tree}"),
        ("buddy", "U", os.environ["CIBUD"] + "^{tree}"),
        ("bundle", "U", "HEAD:apps/live_control_server/services/attack_bundle"),
    ):
        pins[k] = hashlib.sha256(
            subprocess.check_output(["git", "rev-parse", ref], cwd=os.environ[repo])
        ).hexdigest()
    return pins


def recover(data):
    entry = data["previous"][-1]
    ids = set(entry["actions"])
    cards = {
        k: dict(card, actions={a: v for a, v in card["actions"].items() if a in ids})
        for k, card in data["actors"].items()
    }
    cards = {k: v for k, v in cards.items() if v["actions"]}
    prior = dict(
        schema=data["schema"],
        source=data["source"],
        graph=entry["graph"],
        actors=cards,
        programs={k: data["programs"][k] for k in ids},
        previous=data["previous"][:-1],
        subjects={k: data["subjects"][k] for k in cards},
    )
    require(digest(canonical(prior)) == entry["release"], "target facts drift")
    return prior


def run(out):
    ref = here.parent / "posture_sequence_worker/summary.json"
    pins = freeze()

    def construct():
        baseline = gate.load(ref)
        summary = gate.load(here.parent / "posture_sequences/summary.json")
        require(
            baseline["graph"] == summary["graph"] == pins["gold"]
            and gate.load(here.parent / "roster_target_facts/summary.json")["bundle"]
            == pins["roster"],
            "source drift",
        )
        old = gate.load(Path(os.environ["CIROOT"]) / "owned_attacks.json")
        data = deepcopy(old)
        graph, units = read_gold(
            (Path(os.environ["SEQ"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        built, _ = compile_all(graph, units)
        existing = old["programs"]
        parents = summary["programs"]
        require(
            not parents.keys() & existing.keys()
            and all(built[k]["program"] == v for k, v in existing.items())
            and all(built[k]["sha256"] == v for k, v in parents.items()),
            "parent digest",
        )
        positions = gate.load(here.parent / "posture_sequences/control.json")
        controls = {
            k
            for k in parents
            if location(graph.nodes[k]["component_witnesses"][0]) in positions
        }
        reverse = os.environ.get("PYTHONHASHSEED") == "93"
        refused = 0
        for group in (controls, parents.keys() - controls):
            for k in sorted(group, reverse=reverse):
                row = built[k]
                seq = row["program"]["ports"]["offer"]["sequence"]
                grant = install if "choices" in seq else install_repeat
                child = next(iter(seq["choices"])) if "choices" in seq else seq["child"]
                for victim in (child, k):
                    changed = deepcopy(row)
                    if victim == child:
                        target = changed["program"]["ports"]["offer"]["sequence"]
                        if "choices" in target:
                            target["choices"][child] = "0" * 64
                        else:
                            target["sha256"] = "0" * 64
                        changed["sha256"] = digest(canonical(changed["program"]))
                    else:
                        changed["sha256"] = "0" * 64
                    try:
                        grant(graph, data["actors"], k, changed)
                    except Review:
                        refused += 1
                grant(graph, data["actors"], k, row)
                data["programs"][k] = row["program"]
        data["graph"] = pins["gold"]
        history(graph, data, built)
        data["previous"].append(
            dict(release=pins["roster"], graph=old["graph"], actions=sorted(existing))
        )
        require(recover(data) == old, "previous")
        changed = deepcopy(data)
        changed["subjects"].pop(next(iter(changed["subjects"])))
        try:
            recover(changed)
        except KeyError:
            refused += 1
        changed = deepcopy(data)
        changed["subjects"][next(iter(changed["subjects"]))] = {}
        try:
            recover(changed)
        except Review:
            refused += 1
        require(
            set(data["actors"]) == set(data["subjects"])
            and len(data["subjects"]) == 246
            and refused == 12
            and len(controls) == 2
            and len(data["programs"]) == 350,
            "scope",
        )
        out.mkdir()
        bundle = canonical(data)
        (out / "owned_attacks.json").write_bytes(bundle)
        (out / "owned_attacks.sha256").write_text(digest(bundle) + "\n")
        verify(out, data, controls, baseline, reverse)
        require(pins == freeze(), "drift")
        stats = dict(
            preserved=len(existing),
            history=len(data["previous"]),
            owners=len(data["actors"]),
            controls=len(controls),
            transfer=len(parents) - len(controls),
            refused=refused,
            installed=len(data["programs"]),
        )
        summary_out = dict(
            stats=stats,
            graph=data["graph"],
            bundle=digest(bundle),
            catalog=pins["catalog"],
            inputs={
                n: gate.digest(here / n)
                for n in ("verify_install.py", "study.py", "plan.json")
            },
        )
        (out / "summary.json").write_bytes(canonical(summary_out) + b"\n")
        return stats

    with gate.experiment(
        "h5-posture-sequence-roster",
        here / "plan.json",
        ref,
        dict(installation="linked"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
