"""Replay fixed selections through the unmodified host and the actual worker."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from apps.live_control_server.services import attack_worker as worker

root = Path(__file__).resolve().parent.parent
prior = runpy.run_path(str(root / "rank_cantrip_worker/host.py"))
query, canonical, invalid = (prior[k] for k in ("query", "canonical", "invalid"))


def run(out):
    worker.BUNDLE = out / "bundle"
    domain = json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
        "progression"
    ]
    first = [["druid", 1]]
    assert query(first, fixed_choices=[]) == invalid
    worker.stop()
    policy = worker.BUNDLE / "fixed_choices.json"
    raw = Path(os.environ["LFPROGRAM"]).read_bytes()
    policy.write_bytes(raw + b" ")
    result = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert result.returncode and b"fixed choice bundle mismatch" in result.stderr
    policy.write_bytes(raw)
    legacy = prior["run"](out)
    stats = Counter()
    trace = sha256()
    expected = json.loads((out / "expected.json").read_bytes())
    schedules = domain["branches"]
    found = set()

    def check(rows, observations):
        wanted = {}
        observed = dict(observations)
        for k, level in rows:
            profile = schedules[k]
            entries = []
            for e in expected[k]:
                if e["rank"] <= level and e["owner"] in (k, observed.get(k)):
                    entries.append(e)
                    found.add((e["source"], e["choice"]))
            wanted[k] = dict(
                pending=level >= profile["at"] and k not in observed, entries=entries
            )
        actual = query(rows, fixed_choices=observations)
        assert actual == wanted, (rows, observations, actual, wanted)
        choices = [e["choice"] for body in actual.values() for e in body["entries"]]
        if len(choices) > len(set(choices)):
            stats["shared"] += 1
        trace.update(canonical([rows, observations, actual]))

    def picks(rows):
        return [
            [k, next(iter(schedules[k]["branches"]))]
            for k, level in rows
            if level >= schedules[k]["at"]
        ]

    controls = ["druid", "cleric"]
    tracks = controls + sorted(schedules.keys() - set(controls))
    for k in tracks:
        for level in range(1, len(domain["tracks"][k]["rows"]) + 1):
            rows = [[k, level]]
            check(rows, [])
            stats["pending"] += 1
            if selected := picks(rows):
                check(rows, selected)
                stats["selected"] += 1
        branch = next(iter(schedules[k]["branches"]))
        for level, bad in [
            (1, [[k, branch]]),
            (3, [[k, branch]] * 2),
            (3, [[k, "missing"]]),
            (3, [["other", branch]]),
        ]:
            assert query([[k, level]], fixed_choices=bad) == invalid
            stats["invalid"] += 1
        if k == controls[-1]:
            assert len(found) == 11
    assert len(found) == 47
    for left in tracks:
        for right in tracks:
            if left == right:
                continue
            for total in range(2, len(domain["levels"]) + 1):
                for rank in range(1, total):
                    rows = [[left, rank], [right, total - rank]]
                    check(rows, picks(rows)[::-1])
                    stats["mixed"] += 1
    worker.stop()
    check(first, [])
    worker.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest(), legacy=legacy)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
