"""Send observations through the saved Buddy host. Keep expected answers external."""

from collections import Counter
from hashlib import sha256
import json
import runpy
from pathlib import Path
import sys
from apps.live_control_server.services import attack_worker as worker

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_observations/host.py")
)
canonical = prior["canonical"]
invalid = prior["invalid"]


def ask(rows, profile):
    return prior["ask"](rows, training=profile)


def run(out):
    stats = Counter()
    trace = sha256()
    sources = sha256()
    rows = [["fighter", 1], ["wizard", 1]]
    test = dict(first="fighter", scores=dict(strength=12))
    reference = worker.BUNDLE
    assert ask(rows, test) == invalid
    worker.stop()
    worker.BUNDLE = out / "bundle"
    for kind, vector, query in json.loads((out / "saves.json").read_bytes()):
        answer = ask(vector, query)
        assert set(answer) == {"values"}, (kind, vector, answer)
        response = {}
        for axis, row in answer["values"].items():
            assert set(row) == {"sources", "value"} and all(row["sources"])
            owners = sorted(row["sources"].values())
            response[axis] = dict(owners=owners, value=row["value"])
            stats["overlaps"] += int(len(owners) > 1)
        stats[kind] += 1
        trace.update(canonical([kind, vector, query, response]))
        sources.update(canonical([kind, vector, query, answer]))
    assert ask(rows, dict(scores={})) == dict(hold="initial_source")
    sample = ask(rows, test)
    assert sample == ask(rows[::-1], test)
    assert sample["values"]["wisdom"] == dict(value=None, sources={})
    assert sample["values"]["strength"] == dict(
        value=3, sources=dict(fighter_core="fighter")
    )
    stats["holds"] = 2
    for bad in [
        dict(first="absent"),
        dict(scores={"absent": 2}),
        dict(extra=True),
        *(dict(scores={"strength": s}) for s in [0, 31, None, True, 2.5]),
    ]:
        assert ask(rows, test | bad) == invalid
        stats["rejected"] += 1
    assert ask([rows[0], rows[0]], test) == invalid
    stats["rejected"] += 1
    worker.stop()
    assert ask(rows, test) == sample
    stats["repeat"] = 1
    worker.stop()
    worker.BUNDLE = reference
    return dict(
        stats=dict(stats),
        trace=trace.hexdigest(),
        details=sources.hexdigest(),
        prior=prior["run"](out),
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
