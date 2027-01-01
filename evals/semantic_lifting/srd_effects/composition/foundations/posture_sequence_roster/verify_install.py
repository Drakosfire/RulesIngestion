"""Drive the installed stdio surface using the original independent replay checks."""

from contextlib import ExitStack
from unittest.mock import patch
from pathlib import Path
import os
import subprocess
import shutil
import json
import gate
from semantic_lifting.reviewed import require, canonical
from ..strike_worker import replay as scalar
from ..component_worker import replay as typed
from ..choice_worker import replay as choices
from ..repeated_worker import replay as repeated
from ..conditional_hit_worker import replay as conditional
from ..conditional_hit_worker.study import previous
from ..posture_sequence_worker import replay


def verify(out, data, controls, baseline, reverse):
    bundle = out / "bundle"
    source = Path(os.environ["U"]) / "apps/live_control_server/services/attack_bundle"
    require(
        not subprocess.check_output(
            ["git", "status", "--porcelain", "--", str(source)], cwd=os.environ["U"]
        ),
        "dirty bundle",
    )
    shutil.copytree(source, bundle)
    for name in ("owned_attacks.json", "owned_attacks.sha256"):
        shutil.copyfile(out / name, bundle / name)
    release = gate.digest(bundle / "owned_attacks.json")
    binary = Path(os.environ["PROBE"]).with_name("attacks")
    programs = data["programs"]
    prior = set(data["previous"][-1]["actions"])
    smaller = set(data["previous"][-2]["actions"])
    f = Path(__file__).resolve().parents[1]
    with (
        subprocess.Popen(
            [binary, bundle, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
        ) as worker,
        ExitStack() as stack,
    ):

        def send(_paths, _programs, *, cases):
            for q in cases:
                worker.stdin.write(
                    canonical(dict(owned_attack=dict(release=release, query=q))) + b"\n"
                )
                worker.stdin.flush()
                yield json.loads(worker.stdout.readline())

        for module in (scalar, typed, choices, repeated, conditional, replay):
            stack.enter_context(patch.object(module, "batch", send))
        try:
            for label, group in (
                ("controls", controls),
                ("transfer", programs.keys() - prior - controls),
            ):
                _, trace = replay.play(None, programs, group, reverse)
                require(trace == baseline[label], "sequence trace drift")
            comparison = gate.load(f / "conditional_hit_evidence/comparison.json")[
                "candidates"
            ]
            hits = {
                comparison[pos]["key"]
                for pos in gate.load(f / "conditional_hits/control.json")
            }
            proof = gate.load(f / "conditional_hit_worker/summary.json")
            for label, group in (
                ("controls", hits),
                ("transfer", prior - smaller - hits),
            ):
                _, trace = conditional.play(None, programs, group, reverse, comparison)
                require(trace == proof[label], "posture drift")
            require(
                previous(
                    None,
                    dict(data, programs={k: programs[k] for k in smaller}),
                    reverse,
                )
                == 327,
                "historical replay",
            )
        finally:
            worker.stdin.close()
        require(worker.wait() == 0, "worker exit")
