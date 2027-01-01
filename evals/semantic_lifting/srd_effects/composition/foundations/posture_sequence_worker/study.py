"""Replay new parent programs and verify all previously installed trace sets."""

import os
import sys
import subprocess
import hashlib
from pathlib import Path
import gate
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, require
from ..conditional_hit_worker.study import previous
from ..conditional_hit_worker.replay import play as singles
from .replay import play

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    files = dict(
        gold=Path(os.environ["SEQ"]) / "projection.gold",
        roster=Path(os.environ["CIROOT"]) / "owned_attacks.json",
        controls=f / "posture_sequences/control.json",
        sequences=f / "attack_composition/comparison.json",
        source=f / "conditional_hit_evidence/comparison.json",
        targets=f / "roster_target_facts/summary.json",
        catalog=f.parent.parent / "catalog.csv",
        probe=Path(os.environ["PROBE"]),
        batch=root / "scripts/common_replay.py",
        history=f / "conditional_hit_worker/study.py",
    )
    for family in ("strike", "component", "repeated", "choice", "conditional_hit"):
        for name in ("summary.json", "replay.py"):
            files[family + "_" + name.split(".")[0]] = f / (family + "_worker") / name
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


def run(out):
    ref = here.parent / "posture_sequences/summary.json"
    pins = freeze()

    def construct():
        for folder in (
            "semantic_lifting",
            "semantic_graph",
            "scripts",
            os.environ["F"] + "/choice_worker",
            os.environ["F"] + "/conditional_hit_worker",
        ):
            require(
                not subprocess.check_output(
                    ["git", "status", "--porcelain", "--", folder], cwd=os.environ["R"]
                ),
                "modified input",
            )
        prior = gate.load(ref)
        require(
            prior["graph"] == pins["gold"]
            and gate.load(here.parent / "roster_target_facts/summary.json")["bundle"]
            == pins["roster"],
            "release",
        )
        g, u = read_gold(
            (Path(os.environ["SEQ"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        built, _ = compile_all(g, u)
        roster = gate.load(Path(os.environ["CIROOT"]) / "owned_attacks.json")
        old = roster["programs"]
        require(
            len(built) == 528
            and len(old) == 345
            and all(built[k]["program"] == v for k, v in old.items()),
            "prior programs",
        )
        new = set(prior["programs"])
        require(
            len(new) == 5
            and not new.intersection(old)
            and all(built[k]["sha256"] == prior["programs"][k] for k in new),
            "new programs",
        )
        programs = {**old, **{k: built[k]["program"] for k in new}}
        table = gate.load(here.parent / "attack_composition/comparison.json")[
            "sequences"
        ]
        first = {
            table[p]["key"]
            for p in gate.load(here.parent / "posture_sequences/control.json")
        }
        require(len(first) == 2 and first <= new, "controls")
        paths = dict(
            probe=Path(os.environ["PROBE"]),
            bundle=Path(os.environ["U"])
            / "apps/live_control_server/services/attack_bundle",
        )
        reverse = os.environ.get("PYTHONHASHSEED") == "93"
        stats, control = play(paths, programs, first, reverse)
        require(freeze() == pins, "control drift")
        more, transfer = play(paths, programs, new - first, reverse)
        stats.update(more)
        bounded = set(roster["previous"][3]["actions"])
        require(
            previous(
                paths, dict(roster, programs={k: old[k] for k in bounded}), reverse
            )
            == 327,
            "previous",
        )
        comparison = gate.load(
            here.parent / "conditional_hit_evidence/comparison.json"
        )["candidates"]
        hits = {
            comparison[pos]["key"]
            for pos in gate.load(here.parent / "conditional_hits/control.json")
        }
        proof = gate.load(here.parent / "conditional_hit_worker/summary.json")
        for label, group in (
            ("controls", hits),
            ("transfer", old.keys() - bounded - hits),
        ):
            _, trace = singles(paths, old, group, reverse, comparison)
            require(trace == proof[label], "posture trace drift")
        stats.update(controls=len(first), transfer=len(new - first), preserved=len(old))
        require(stats["orders"] == 18 and freeze() == pins, "order inventory or drift")
        summary = dict(
            stats=dict(stats),
            controls=control,
            transfer=transfer,
            graph=pins["gold"],
            inputs={
                f: gate.digest(here / f) for f in ("study.py", "plan.json", "replay.py")
            },
        )
        out.mkdir()
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return dict(stats)

    with gate.experiment(
        "h4-posture-sequence-worker",
        here / "plan.json",
        ref,
        dict(replay="sequence"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
