"""Exercise submitted gains through Buddy. The worker receives no expected answers."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import shutil
import sys
from apps.live_control_server.services import attack_worker as worker

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_branch_worker/host.py")
)
canonical = prior["canonical"]
invalid = prior["invalid"]


def ask(rows, profile):
    return worker.ask(
        dict(
            rank_lookup=dict(ranks=rows, total=sum(n for _, n in rows), growth=profile)
        )
    )


def run(out):
    trace = sha256()
    stats = Counter()
    rows = [["fighter", 2], ["wizard", 2]]
    assert ask(rows, {}) == invalid
    worker.stop()
    worker.BUNDLE = out / "bundle"
    stats["rollback"] += 1
    for kind, vector, query in json.loads((out / "inputs.json").read_bytes()):
        actual = ask(vector, query)
        assert "pools" in actual, (kind, vector, query, actual)
        stats[kind] += 1
        stats["holds"] += int("hold" in actual)
        trace.update(canonical([kind, vector, query, actual]))

    pools = {"10": 2, "6": 2}
    for query, hold in [
        ({}, "initial_source"),
        ({"first": "wizard"}, "score"),
        ({"score": 14}, "initial_source"),
    ]:
        assert ask(rows, query) == dict(base=None, pools=pools, hold=hold)
        stats["unknown"] += 1
    groups = [["fighter", ["fixed"]], ["wizard", [1, 6]]]
    for vector in [rows, rows[::-1]]:
        for gains in [groups, groups[::-1]]:
            assert ask(vector, dict(first="fighter", score=14, gains=gains)) == dict(
                base=31, pools=pools
            )
            stats["mixed"] += 1
    shared = [["cleric", 2], ["bard", 1], ["rogue", 2]]
    assert ask(shared, dict(first="cleric", score=10)) == dict(pools={"8": 5}, base=28)
    stats["mixed"] += 1
    ok = dict(first="fighter", score=14)
    for fault in [
        dict(score=0),
        dict(score=31),
        dict(score=True),
        dict(first="cleric"),
        dict(first=""),
        dict(gains=None),
        dict(gains=[]),
        dict(gains=[groups[0], groups[0]]),
        dict(gains=[groups[1]]),
        dict(gains=[groups[0], ["wizard", [0, 1]]]),
        dict(gains=[groups[0], ["wizard", [7, 1]]]),
        dict(gains=[groups[0], ["wizard", [None, 1]]]),
        dict(gains=[groups[0], ["wizard", [1]]]),
        dict(gains=[groups[0], ["bard", [1, 1]]]),
        dict(balance=2),
    ]:
        assert ask(rows, ok | fault) == invalid, fault
        stats["rejected"] += 1
    sample = ask(rows, ok)
    worker.stop()
    assert ask(rows, ok) == sample
    stats["replay"] += 1
    worker.stop()
    old = out / "old-change"
    shutil.copytree(out / "empty", old)
    shutil.copyfile(os.environ["CPROGRAM"], old / "progression.json")
    worker.BUNDLE = old
    return dict(stats=dict(stats), trace=trace.hexdigest(), prior=prior["run"](out))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
