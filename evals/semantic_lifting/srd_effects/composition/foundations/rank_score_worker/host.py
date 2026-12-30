"""Use the pinned Buddy pipe. No sheet or World is read."""

import json
import os
from pathlib import Path
from itertools import permutations, product
from hashlib import sha256
import sys
import subprocess
from collections import Counter
from apps.live_control_server.services import attack_worker as w


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def run(out):
    w.BUNDLE = out / "bundle"
    stats = Counter()
    evidence = json.loads((out / "reference.json").read_bytes())
    order = evidence["keys"]

    def vector(xs):
        return dict(zip(order, xs, strict=True))

    pairs = [(k, d) for k, v in evidence["increments"].items() for d in v]

    def request(base, scope, method, **extra):
        owner, change = scope
        return dict(
            base=vector(base),
            delta=vector(change),
            domain=owner,
            method=method,
            **extra,
        )

    def ask(q):
        return w.ask(dict(starting_scores=q))

    old = dict(rank_lookup=dict(ranks=[["fighter", 4], ["wizard", 10]], total=14))
    baseline = w.ask(old)
    sample = request(evidence["fixed"], pairs[0], "array")
    invalid = {"status": "invalid"}
    assert baseline != invalid and ask(sample) == invalid
    w.stop()
    profile = w.BUNDLE / "starting_scores.json"
    raw = Path(os.environ["SXPROGRAM"]).read_bytes()
    profile.write_bytes(raw + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(w.BUNDLE), "--stdio"],
        capture_output=True,
        input=b"",
        timeout=20,
    )
    assert bad.returncode and b"assignment bundle mismatch" in bad.stderr
    profile.write_bytes(raw)
    assert w.ask(old) == baseline
    stats["prior"] = 1
    trace = sha256()

    def check(q, expected):
        observed = ask(q)
        assert observed == expected, (q, expected, observed)
        trace.update(canonical([q, observed]))

    def expected(base, scope, remaining=None):
        scores = [x + y for x, y in zip(base, scope[1], strict=True)]
        return dict(
            scores=vector(scores),
            modifiers=vector((v - 10) // 2 for v in scores),
            remaining=remaining,
        )

    for scope in pairs:
        for values in permutations(evidence["fixed"]):
            check(request(values, scope, "array"), expected(values, scope))
            stats["array"] += 1
        stats["adjustments"] += 1
    stats["transfer"] = len(evidence["increments"]) - 1
    costs = {int(k): v for k, v in evidence["costs"].items()}
    for i, values in enumerate(product(sorted(costs), repeat=len(order))):
        scope = pairs[i % len(pairs)]
        left = evidence["budget"] - sum(costs[n] for n in values)
        check(
            request(values, scope, "budget"),
            expected(values, scope, left) if left >= 0 else invalid,
        )
        stats["points"] += 1
        stats["affordable"] += int(left >= 0)
    for i, obs in enumerate(product(range(1, 7), repeat=4)):
        scope = pairs[i % len(pairs)]
        matrix = [
            obs,
            (2, 4, 4, 6),
            (1, 2, 2, 3),
            (1, 1, 1, 1),
            (6, 6, 6, 6),
            (3, 4, 5, 6),
        ]
        values = [sum(r) - min(r) for r in reversed(matrix)]
        roll = request(values, scope, "roll", rolls=matrix)
        check(roll, expected(values, scope))
        stats["rolls"] += 1
    for owner, deltas in evidence["increments"].items():
        for bits in product(range(3), repeat=len(order)):
            if sum(bits) == 3 and list(bits) not in deltas:
                check(dict(sample, domain=owner, delta=vector(bits)), invalid)
                stats["refused"] += 1
    for q in [
        dict(sample, domain=""),
        dict(sample, delta={}),
        dict(sample, base={}),
        dict(sample, method="other"),
        dict(sample, amount=20),
        dict(sample, rolls=[]),
        dict(sample, base=dict(sample["base"], extra=1)),
        dict(sample, base=dict.fromkeys(order, True)),
        dict(sample, method="roll"),
        dict(roll, rolls=[(1, 2, 3, 7)] * 6),
        dict(roll, rolls=matrix[:-1]),
        dict(roll, base=vector([18] * 6)),
        dict(roll, rolls=[(1, 1, 1, 1)] * 6),
    ]:
        check(q, invalid)
        stats["refused"] += 1
    first = ask(sample)
    w.stop()
    assert ask(sample) == first and w.ask(old) == baseline
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    root = Path(sys.argv[1])
    (root / "observed.json").write_bytes(canonical(run(root)))
