"""Replay group changes through the unmodified host and the actual worker."""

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
prior = runpy.run_path(str(root / "rank_roster/host.py"))
query, canonical, invalid = (prior[k] for k in ("query", "canonical", "invalid"))


def run(out):
    worker.BUNDLE = out / "bundle"
    domain = json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
        "progression"
    ]
    sources = domain["selection"]["sources"]
    expected = json.loads((root / "rank_cantrip_changes/summary.json").read_bytes())[
        "rules"
    ]
    first = [["wizard", 1]]
    assert query(first, free_windows=True) == invalid
    worker.stop()
    policy = worker.BUNDLE / "free_changes.json"
    raw = Path(os.environ["LCPROGRAM"]).read_bytes()
    policy.write_bytes(raw + b" ")
    result = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert result.returncode and b"choice policy bundle mismatch" in result.stderr
    policy.write_bytes(raw)
    legacy = prior["run"](out)
    stats = Counter()
    trace = sha256()
    controls = ["wizard", "cleric"]
    for owner in controls + sorted(expected.keys() - set(controls)):
        stats["controls" if owner in controls else "transfer"] += 1
        src = sources[owner]
        ids = sorted(k for k, t in src["options"].items() if t == 0)
        other = next(k for k in sorted(src["options"]) if src["options"][k] > 0)
        foreign = next(
            k for k in sorted(domain["selection"]["labels"]) if k not in src["options"]
        )
        counts = [int(r[src["cantrips"]]) for r in domain["tracks"][owner]["rows"]]
        for rank, new in enumerate(counts, 1):
            rows = [[owner, rank]]
            assert query(rows, free_windows=True) == {owner: expected[owner]}
            stats["limits"] += 1
            for event in ["refresh", "advance" if rank > 1 else "initial"]:
                stats[event] += 1
                old = (
                    0
                    if event == "initial"
                    else counts[rank - 1 - int(event == "advance")]
                )
                previous = ids[:old]
                limit = int(event == expected[owner]["event"])
                if event == "advance" and new > old:
                    stats["growth"] += new - old

                def check(chosen):
                    q = dict(source=owner, moment=event, after=dict(selected=chosen))
                    if old:
                        q["before"] = dict(selected=previous)
                    got = query(rows, free_proposal=q)
                    removed = len(set(previous) - set(chosen))
                    assert got == dict(
                        allowance=limit,
                        removed=removed,
                        growth=new - old,
                        within_limit=removed <= limit,
                    ), (q, got)
                    stats["allowed" if got["within_limit"] else "over"] += 1
                    trace.update(canonical([rows, q, got]))
                    return q, got

                q, result = check(ids[:new][::-1])
                if old:
                    for offset in sorted({1, 2, min(old, len(ids) - new)}):
                        if 0 < offset <= old and offset + new <= len(ids):
                            check(ids[offset : offset + new])
                if event == "refresh":
                    for extra in ids[new:]:
                        check(ids[: new - 1] + [extra])
                    stats["cantrips"] += len(ids)
                if rank < 20:
                    second = "cleric" if owner == "wizard" else "wizard"
                    mixed = rows + [[second, 20 - rank]]
                    assert (
                        query(mixed, free_proposal=q)
                        == result
                        == query(mixed[::-1], free_proposal=q)
                    )
                    if old:
                        swap, status = check(ids[1 : 1 + new])
                        assert (
                            query(mixed, free_proposal=swap)
                            == status
                            == query(mixed[::-1], free_proposal=swap)
                        )
                    stats["mixed"] += 1
                bad = [
                    dict(q, after=dict(selected=xs))
                    for xs in [
                        ids[: new - 1],
                        ids[: new - 1] + [ids[0]],
                        ids[: new - 1] + [other],
                        ids[: new - 1] + [foreign],
                    ]
                ]
                bad.append(
                    dict(q, after=dict(selected=ids[:new], collection=ids[:new]))
                )
                bad.append(dict(q, before=dict(selected=[])))
                for packet in bad:
                    assert query(rows, free_proposal=packet) == invalid, packet
                    stats["refused"] += 1
    for owner in sorted(sources.keys() - expected.keys()):
        rows = [[owner, 1]]
        assert query(rows, free_windows=True) == {}
        assert (
            query(
                rows,
                free_proposal=dict(
                    source=owner, moment="initial", after=dict(selected=[])
                ),
            )
            == invalid
        )
        stats["outside"] += 1
    worker.stop()
    assert query(first, free_windows=True) == {"wizard": expected["wizard"]}
    worker.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest(), snapshot=legacy)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
