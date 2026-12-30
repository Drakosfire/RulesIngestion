"""Compare observed decisions to independent printed expectations on the Buddy transport."""

from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import json
import os
import runpy
import subprocess
import sys
from apps.live_control_server.services import attack_worker as worker

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_collection_worker/host.py")
)
query, canonical, invalid = (prior[k] for k in ("query", "canonical", "invalid"))

# Reviewed examples on pages 37, 38, 42 and 43. Do not generate the
# expectation from the compiled choices being tested.
cases = [
    (
        "cleric",
        "cleric_divine_order",
        "Divine Order",
        1,
        {"cleric_protector": "Protector", "cleric_thaumaturge": "Thaumaturge"},
        0,
        {},
    ),
    (
        "cleric",
        "cleric_blessed_strikes",
        "Blessed Strikes",
        7,
        {
            "cleric_potent_spellcasting": "Potent Spellcasting",
            "cleric_divine_strike": "Divine Strike",
        },
        14,
        {
            "cleric_potent_spellcasting": "cleric_improved_potent",
            "cleric_divine_strike": "cleric_improved_divine_strike",
        },
    ),
    (
        "druid",
        "druid_primal_order",
        "Primal Order",
        1,
        {"druid_warden": "Warden", "druid_magician": "Magician"},
        0,
        {},
    ),
    (
        "druid",
        "druid_elemental_fury",
        "Elemental Fury",
        7,
        {
            "druid_potent_spellcasting": "Potent Spellcasting",
            "druid_primal_strike": "Primal Strike",
        },
        15,
        {
            "druid_potent_spellcasting": "druid_improved_potent",
            "druid_primal_strike": "druid_improved_primal",
        },
    ),
]


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = out / "bundle"

    def ask(rows, picks=(), branches=()):
        return query(rows, alternatives=dict(branches=branches, picks=picks))

    first = [["cleric", 1]]
    assert ask(first) == invalid
    worker.stop()
    path = worker.BUNDLE / "alternatives.json"
    raw = Path(os.environ["FCPROGRAM"]).read_bytes()
    path.write_bytes(raw + b" ")
    failed = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert failed.returncode and b"alternatives bundle mismatch" in failed.stderr
    path.write_bytes(raw)
    stats = Counter()
    trace = sha256()
    tracks = sorted(
        json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
            "progression"
        ]["tracks"]
    )

    def compare(rows, kind):
        levels = dict(rows)
        active = [c for c in cases if levels.get(c[0], 0) >= c[3]]
        exhaust = set(levels) <= {"cleric", "druid"}
        stats[kind] += 1
        for selected in product(
            *[([None, *c[4]] if exhaust else [None]) for c in active]
        ):
            expected = {}
            picks = []
            for (track, key, title, rank, options, upgrade, clauses), choice in zip(
                active, selected, strict=True
            ):
                qualified = {}
                if choice is None:
                    stats["pending"] += 1
                else:
                    picks.append([key, [choice]])
                    if choice in clauses and levels[track] >= upgrade:
                        qualified[clauses[choice]] = dict(
                            option=choice, rank=upgrade, title="Improved " + title
                        )
                        stats["qualified"] += 1
                expected[key] = dict(
                    track=track,
                    owner=track,
                    rank=rank,
                    title=title,
                    count=1,
                    options=options,
                    selected=[choice] if choice else None,
                    qualified=qualified,
                )
            actual = ask(rows, picks)
            assert canonical(actual) == canonical(expected), (
                rows,
                picks,
                expected,
                actual,
            )
            if exhaust:
                stats["single" if len(rows) == 1 else "mixed"] += 1
            trace.update(canonical([rows, picks, actual]))

    for track in tracks:
        for n in range(1, 21):
            compare([[track, n]], "ranks")
    for a, b in permutations(tracks, 2):
        for x in range(1, 20):
            for y in range(1, 21 - x):
                compare([[a, x], [b, y]], "pairs")
    for track, key, title, rank, options, upgrade, clauses in cases:
        a, b = options
        picked = [key, [a]]
        for wrong in [
            [[key, []]],
            [[key, [a, b]]],
            [[key, [a, a]]],
            [picked, picked],
            [[key, ["missing"]]],
            [["unknown", [a]]],
            [[key, [key]]],
        ]:
            assert ask([[track, rank]], wrong) == invalid
            stats["invalid"] += 1
        assert ask([["wizard", rank]], [picked]) == invalid
        stats["invalid"] += 1
        if rank > 1:
            assert ask([[track, rank - 1]], [picked]) == invalid
            stats["invalid"] += 1
    for track, other in [("cleric", "druid"), ("druid", "cleric")]:
        key = next(c[1] for c in cases if c[0] == track and c[3] == 7)
        assert (
            ask([[track, 7], [other, 7]], [[key, [other + "_potent_spellcasting"]]])
            == invalid
        )
        stats["invalid"] += 1
    assert ask(first, branches=[["cleric", "premature"]]) == invalid
    stats["invalid"] += 1
    worker.stop()
    assert ask(first)["cleric_divine_order"]["selected"] is None
    worker.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest(), legacy=legacy)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
