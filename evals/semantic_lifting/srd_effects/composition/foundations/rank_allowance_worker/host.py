"""Query sealed class limits through Buddy, without copying expected values into the host."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
from apps.live_control_server.services import attack_worker as worker

training = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_training_worker/host.py")
)
canonical = training["canonical"]
invalid = training["invalid"]
ask = training["prior"]["ask"]


def run(out):
    reference = worker.BUNDLE
    sample = [["cleric", 3], ["paladin", 3]]
    assert ask(sample, allowances=True) == invalid
    worker.stop()
    worker.BUNDLE = out / "bundle"
    trace = sha256()
    stats = Counter()
    for kind, rows in json.loads((out / "ranks.json").read_bytes()):
        got = ask(rows, allowances=True)
        assert got != invalid
        stats[kind] += 1
        stats["overlaps"] += int(len({v["column"] for v in got.values()}) < len(got))
        trace.update(canonical([kind, rows, got]))
    for k, n in [
        ("cleric", 1),
        ("druid", 1),
        ("monk", 1),
        ("paladin", 1),
        ("paladin", 2),
        ("sorcerer", 1),
    ]:
        assert ask([[k, n]], allowances=True) == {}
        stats["absent"] += 1
    for bad in [False, 0, None, "on", {}, []]:
        assert ask(sample, allowances=bad) == invalid
        stats["rejected"] += 1
    for bad in [
        [sample[0], sample[0]],
        [["unknown", 2]],
        [["fighter", 21]],
        [["fighter", 0]],
    ]:
        assert ask(bad, allowances=True) == invalid
        stats["rejected"] += 1
    result = ask(sample, allowances=True)
    worker.stop()
    assert result == ask(sample[::-1], allowances=True) and len(result) == 2
    stats["repeat"] = 1
    worker.stop()
    worker.BUNDLE = reference
    return dict(stats=dict(stats), trace=trace.hexdigest(), prior=training["run"](out))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
