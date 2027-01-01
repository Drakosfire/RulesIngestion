"""Replay the unmodified earlier transport, then attach the candidate terms."""

import json
from hashlib import sha256
from pathlib import Path
import os
import runpy
import subprocess
import sys

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_option_revisions/host.py")
)
query, canonical, invalid, worker = (
    prior[k] for k in ("query", "canonical", "invalid", "worker")
)


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = out / "bundle"
    path = worker.BUNDLE / "ranked_offsets.json"
    one = [["wizard", 1]]
    assert query(one, offsets={}) == invalid
    worker.stop()
    raw = Path(os.environ["CSPROGRAM"]).read_bytes()
    path.write_bytes(raw + b" ")
    altered = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        capture_output=True,
        input=b"",
        timeout=20,
    )
    assert altered.returncode and b"offset bundle mismatch" in altered.stderr, (
        altered.stderr
    )
    path.write_bytes(raw)
    checks = json.loads((out / "cases.json").read_bytes())
    trace = sha256()
    totals = {}
    for kind, rows, scores, expected in checks:
        value = query(rows, offsets=scores)
        assert canonical(value) == canonical(expected), (rows, scores, value, expected)
        totals[kind] = totals.get(kind, 0) + 1
        if kind in ("ranks", "pairs"):
            flat = {k: dict(axis=v["axis"], **v["values"]) for k, v in value.items()}
            trace.update(canonical([rows, flat]))
    bad = [None, [], True, {"invalid": 14}] + [
        {"intelligence": v} for v in (True, 0, -1, 31, "14", 2.0, None)
    ]
    for data in bad:
        assert query(one, offsets=data) == invalid, data
    assert query(one + one, offsets={}) == invalid
    assert query(one, offsets={}, allowances=True) == invalid
    assert query([["other", 1]], offsets={}) == invalid
    assert worker.ask(dict(rank_lookup=dict(ranks=one, total=2, offsets={}))) == invalid
    worker.stop()
    path.unlink()
    assert query(one, offsets={}) == invalid
    worker.stop()
    path.write_bytes(raw)
    assert query(one, offsets={}) == {
        "wizard": {"axis": "intelligence", "values": None}
    }
    worker.stop()
    return dict(
        legacy=legacy,
        trace=trace.hexdigest(),
        stats=dict(totals, refused=len(bad) + 7, upgrades=1),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
