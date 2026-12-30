"""Record offered domains and submit the values from the worker."""

from collections import Counter
from hashlib import sha256
import json
from itertools import permutations
from pathlib import Path
import runpy
import sys
from apps.live_control_server.services import attack_worker as worker

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_growth_worker/host.py")
)
canonical = prior["canonical"]
invalid = prior["invalid"]


def ask(rows, **query):
    return worker.ask(
        dict(rank_lookup=dict(ranks=rows, total=sum(n for _, n in rows), **query))
    )


def run(out):
    stats = Counter()
    trace = sha256()
    reference = worker.BUNDLE
    worker.BUNDLE = out / "bundle"
    single = {}
    owners = json.loads((out / "tracks.json").read_bytes())
    for k in owners:
        for rank in range(1, 21):
            rows = [[k, rank]]
            domain = ask(rows, branch_options=True)
            assert domain.keys() <= {k}
            single[k, rank] = domain
            trace.update(canonical([rows, domain]))
            stats["single"] += 1
            if k not in domain:
                stats["premature"] += 1
                continue
            (option,) = domain[k]
            got = ask(rows, branches=[[k, option]])[k]
            assert got["selected"] == option and got["pending"] is False
            cells = [(i["rank"], i["index"]) for i in got["occurrences"]]
            if len(cells) != len(set(cells)):
                stats["multi"] += 1
            assert any(i["owner"] == option for i in got["occurrences"])
            stats["options"] += 1
    for k in owners:
        (option,) = single[k, 20][k]
        for rank in range(1, 21):
            if single[k, rank]:
                break
            assert ask([[k, rank]], branches=[[k, option]]) == invalid
        other = next(key for key in owners if key != k)
        for fault in [
            dict(branch_options=False),
            dict(branch_options=None),
            dict(branch_options=True, branches=[]),
            dict(branches=[[k, next(iter(single[other, 20][other]))]]),
        ]:
            assert ask([[k, 3]], **fault) == invalid
            stats["rejected"] += 1
    for a, b in permutations(sorted(owners), 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                rows = [[a, i], [b, j]]
                domain = ask(rows, branch_options=True)
                assert domain == single[a, i] | single[b, j]
                trace.update(canonical([rows, domain]))
                stats["paired"] += 1
    worker.stop()
    assert ask(rows, branch_options=True) == domain
    stats["repeat"] += 1
    worker.stop()
    worker.BUNDLE = reference
    return dict(stats=dict(stats), trace=trace.hexdigest(), prior=prior["run"](out))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
