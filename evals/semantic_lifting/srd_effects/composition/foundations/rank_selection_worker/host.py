"""Observe the actual process. Earlier comparisons retain their original rollback control."""

import json
import os
import runpy
import shutil
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from apps.live_control_server.services import attack_worker as worker

root = Path(__file__).resolve().parent.parent
prior = runpy.run_path(str(root / "rank_pool_worker/host.py"))
canonical = prior["canonical"]


def query(rows, **fields):
    request = dict(total=sum(r for _, r in rows), ranks=rows, selection=True)
    return worker.ask({"rank_lookup": {**request, **fields}})


def compare(out):
    invalid = {"status": "invalid"}
    sample = [["ranger", 4], ["sorcerer", 3]]
    assert query(sample) == invalid
    worker.stop()
    worker.BUNDLE = out / "bundle"
    port = json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
        "progression"
    ]
    labels = port["selection"]["labels"]
    controls = ["sorcerer", "wizard"]
    active = set(port["selection"]["sources"])
    for other in port["tracks"].keys() - active:
        assert query([[other, 1]]) == dict(sources={}, otherwise="outside")
    trace = sha256()
    counts = Counter(refused=2)
    samples = {}
    for owner in controls + sorted(active - set(controls)):
        for rank in range(1, 21):
            packet = query([[owner, rank]])
            assert set(packet) == {"sources", "otherwise"} and set(
                packet["sources"]
            ) == {owner}
            group = packet["sources"][owner]
            assert set(group) == {"cantrips", "prepared", "ceiling", "options"}
            samples[owner, rank] = group
            counts["limits"] += 1
            assert set(group["options"]) <= labels.keys()
            for key in sorted(labels):
                status = packet["otherwise"]
                if key in group["options"]:
                    label, tier, status = group["options"][key]
                    assert label == labels[key]
                    assert tier == port["selection"]["sources"][owner]["options"].get(
                        key
                    )
                trace.update(
                    canonical(
                        [
                            owner,
                            rank,
                            key,
                            group["cantrips"],
                            group["prepared"],
                            group["ceiling"],
                            status,
                        ]
                    )
                )
                counts[status] += 1
                counts["tiers"] += 1
        counts["transfer"] += int(owner not in controls)
    for rows in [
        sample,
        [["paladin", 1], ["ranger", 1], ["warlock", 5]],
        [["fighter", 1], ["wizard", 4], ["cleric", 10]],
    ]:
        got = query(rows)
        assert got["sources"] == {k: samples[k, r] for k, r in rows if k in active}
        assert query(rows[::-1]) == got
        counts["mixed"] += 1
    for fault in [
        dict(selection=False),
        dict(selection=1),
        dict(selection=None),
        dict(pools=True),
        dict(scores={}),
        dict(ranks=[["ranger", 7], ["ranger", 0]]),
        dict(total=8),
        dict(prepared=True),
    ]:
        assert query(sample, **fault) == invalid
        counts["invalid"] += 1
    value = query(sample)
    worker.stop()
    assert query(sample) == value
    worker.stop()
    counts["replay"] += 1
    entry = out / "entry"
    shutil.copytree(out / "empty", entry)
    shutil.copyfile(os.environ["ENTRYPROGRAM"], entry / "progression.json")
    worker.BUNDLE = entry
    previous = prior["compare"](out)
    return dict(trace=trace.hexdigest(), stats=dict(counts), prior=previous)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(compare(out)))
