"""Evaluate observed selections through the same request boundary used by Buddy."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
import os
from pathlib import Path
import runpy
import shutil
import sys

from apps.live_control_server.services import attack_worker as worker

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_change_worker/host.py")
)
canonical = prior["canonical"]
invalid = prior["invalid"]


def lookup(rows, picks):
    return prior["query"](rows, branches=picks)


def run(out):
    first = ["fighter", "wizard"]
    port = json.loads(Path(os.environ["BRPROGRAM"]).read_bytes())["ports"][
        "progression"
    ]["branches"]
    counts = Counter(controls=len(first), transfer=len(port) - len(first))

    def option(k):
        return next(iter(port[k]["branches"]))

    def choice(k, n):
        return option(k) if n >= port[k]["at"] else None

    def read(value, key, rank, pick):
        row = value[key]
        config = port[key]
        assert row["at"] == config["at"] and row["selected"] == pick
        assert row["pending"] is (rank >= config["at"] and pick is None)
        entries = []
        for item in row["occurrences"]:
            pos = item["anchor"]
            head = config["definitions"][pos]
            assert item["owner"] == head["owner"] and item["title"] == head["title"]
            assert item["owner"] in (key, pick)
            assert item["repeat"] is (item["rank"] > head["rank"])
            entries.append((item["rank"], item["index"], pos))
        return sha256(canonical(entries)).hexdigest()

    probe = [["fighter", 3]]
    assert lookup(probe, []) == invalid
    worker.stop()
    counts["rollback"] += 1
    worker.BUNDLE = out / "bundle"
    trace = sha256()
    singles = {}
    for owner in first + sorted(port.keys() - set(first)):
        for n in range(1, 21):
            rows = [[owner, n]]
            eligible = choice(owner, n)
            for pick in [None] + ([eligible] if eligible else []):
                got = lookup(rows, [[owner, pick]] if pick else [])
                assert set(got) == {owner}
                observed = read(got, owner, n, pick)
                singles[owner, n, pick] = observed
                trace.update(canonical([owner, n, pick, observed]))
                if eligible:
                    counts["selected" if pick else "unresolved"] += 1
            if not eligible:
                assert lookup(rows, [[owner, option(owner)]]) == invalid
                counts["premature"] += 1
        other = next(k for k in sorted(port) if k != owner)
        good = [owner, option(owner)]
        for bad in [
            [good, good],
            [[owner, option(other)]],
            [[other, option(other)]],
            [[owner, ""]],
            None,
        ]:
            assert lookup(rows, bad) == invalid
            counts["rejected"] += 1
    for a, b in permutations(sorted(port), 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                rows = [[a, i], [b, j]]
                picks = [[k, choice(k, n)] for k, n in rows if choice(k, n)]
                value = lookup(rows, picks)
                assert set(value) == {a, b}
                packet = []
                for k, n in rows:
                    obs = read(value, k, n, choice(k, n))
                    assert obs == singles[k, n, choice(k, n)]
                    packet.append([k, n, obs])
                trace.update(canonical(packet))
                counts["pairs"] += 1
    sample = lookup(probe, [])
    worker.stop()
    assert lookup(probe, []) == sample
    worker.stop()
    counts["replay"] += 1
    old = out / "old-selection"
    shutil.copytree(out / "empty", old)
    shutil.copyfile(os.environ["SPROGRAM"], old / "progression.json")
    worker.BUNDLE = old
    return dict(trace=trace.hexdigest(), stats=dict(counts), prior=prior["run"](out))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
