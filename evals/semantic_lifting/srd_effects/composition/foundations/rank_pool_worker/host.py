"""Observe capacity, score, and rank answers via the installed Buddy pipe."""

import json
import runpy
import sys
from hashlib import sha256
from pathlib import Path

from apps.live_control_server.services import attack_worker as worker

root = Path(__file__).resolve().parent.parent
cases = runpy.run_path(str(root / "rank_pools/inputs.py"))["cases"]
entry = runpy.run_path(str(root / "rank_entry_worker/host.py"))
canonical = entry["canonical"]


def compare(out):
    replay = entry["compare"](out, prior_entry=True)
    worker.BUNDLE = out / "bundle"
    keys = sorted(
        json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
            "progression"
        ]["tracks"]
    )
    counts = dict(singles=0, pairs=0, mixed=0, holds=0, separate=0)
    trace = sha256()
    for kind, rows in cases(keys):
        result = worker.ask(
            dict(
                rank_lookup=dict(total=sum(v for _, v in rows), ranks=rows, pools=True)
            )
        )
        assert result.keys() == {"shared", "independent"}
        counts[kind] += 1
        counts["holds"] += int((result["shared"] or {}).get("held") is True)
        counts["separate"] += int(bool(result["independent"]))
        trace.update(canonical([rows, result]))
    sample = dict(total=7, ranks=[["sorcerer", 3], ["ranger", 4]], pools=True)
    bad = [
        dict(sample, **arg)
        for arg in [
            dict(total=3),
            dict(scores={}),
            dict(pools=1),
            dict(pools=False),
            dict(pools="yes"),
            dict(ranks=[["unknown", 7]]),
            dict(ranks=[["ranger", 3], ["ranger", 4]]),
            dict(permission=True),
        ]
    ]
    for fault in bad:
        assert worker.ask(dict(rank_lookup=fault)) == dict(status="invalid")
    result = worker.ask(dict(rank_lookup=sample))
    assert result["shared"]["counts"][:3] == [4, 3, 2]
    worker.stop()
    sample["ranks"].reverse()
    assert worker.ask(dict(rank_lookup=sample)) == result
    worker.stop()
    return dict(
        trace=trace.hexdigest(), stats=dict(counts, invalid=len(bad)), prior=replay
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(compare(out)))
