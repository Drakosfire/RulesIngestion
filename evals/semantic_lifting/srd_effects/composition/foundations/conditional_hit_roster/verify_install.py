"""Check installed responses against all five frozen replay populations."""

import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from semantic_lifting.reviewed import canonical, digest, require
from ..strike_worker import replay as scalar
from ..component_worker import replay as typed

from ..choice_worker import replay as choices
from ..repeated_worker import replay as repeated

from ..conditional_hit_worker import replay as conditional

here = Path(__file__).resolve().parent


def run(binary, bundle):
    raw = (bundle / "owned_attacks.json").read_bytes()
    release = json.loads((here / "summary.json").read_bytes())["bundle"]
    require(digest(raw) == release, "different release")
    data = json.loads(raw)
    programs = data["programs"]
    old = set(data["previous"][0]["actions"])
    middle = set(data["previous"][1]["actions"])
    bounded = set(data["previous"][2]["actions"])
    previous = set(data["previous"][3]["actions"])
    comparison = json.loads(
        (here.parent / "conditional_hit_evidence/comparison.json").read_bytes()
    )["candidates"]
    with subprocess.Popen(
        [binary, bundle, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as worker:

        def send(_paths, _programs, *, cases):
            for q in cases:
                worker.stdin.write(
                    canonical(dict(owned_attack=dict(release=release, query=q))) + b"\n"
                )
                worker.stdin.flush()
                yield json.loads(worker.stdout.readline())

        for replay, keys, controls, proof in [
            (
                conditional,
                programs.keys() - previous,
                "conditional_hits",
                "conditional_hit_worker",
            ),
            (scalar, old, "owned_strikes", "strike_worker"),
            (typed, middle - old, "strike_components", "component_worker"),
            (choices, previous - bounded, "choice_offers", "choice_worker"),
            (repeated, bounded - middle, "repeated_offers", "repeated_worker"),
        ]:
            locs = json.loads((here.parent / controls / "control.json").read_bytes())
            expected = json.loads((here.parent / proof / "summary.json").read_bytes())
            first = {
                k
                for card in data["actors"].values()
                for k, action in card["actions"].items()
                if action["at"] in locs
            }
            require(len(first) == 2 and first < keys, "scope")
            with patch.object(replay, "batch", send):
                for label, selected in [
                    ("controls", first),
                    ("transfer", keys - first),
                ]:
                    stats, trace = replay.play(
                        None,
                        programs,
                        selected,
                        True,
                        *([comparison] if replay is conditional else []),
                    )
                    require(
                        (
                            trace
                            if replay in (repeated, choices, conditional)
                            else digest(canonical(trace))
                        )
                        == expected[label],
                        "installed result drift",
                    )
                    print(
                        proof,
                        label,
                        len(selected),
                        stats["paid"]
                        if replay is not conditional
                        else stats["replayed"] - stats["refused"],
                        stats["refused"],
                        stats["replayed"],
                        flush=True,
                    )
        worker.stdin.close()
        require(worker.wait() == 0, "worker exit")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
