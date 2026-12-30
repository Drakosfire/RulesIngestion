"""Observe the same subprocess and release loader as the authenticated host."""

import json
import os
from pathlib import Path
from itertools import combinations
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
    data = json.loads((out / "reference.json").read_bytes())
    order = "strength dexterity constitution intelligence wisdom charisma".split()
    keys = {s[:3].upper(): s for s in order}
    scores = dict(zip(order, [15, 14, 13, 12, 10, 8], strict=True))
    old = [
        dict(rank_lookup=dict(ranks=[["fighter", 1]], total=1)),
        dict(starting_scores=dict(observations=[[1, 2, 3, 4]] * 6)),
    ]
    prior = [w.ask(q) for q in old]
    invalid = {"status": "invalid"}

    def ask(x):
        return w.ask(dict(starting_skills=x))

    first = None
    assert prior[0]["bonus"] == 2 and prior[1] == {"totals": [9] * 6}
    assert (
        ask(
            dict(
                owner="fighter",
                domain="background_acolyte",
                selected=["skill_athletics", "skill_insight"],
                scores=scores,
            )
        )
        == invalid
    )
    w.stop()
    profile = w.BUNDLE / "starting_skills.json"
    raw = Path(os.environ["SKPROGRAM"]).read_bytes()
    profile.write_bytes(raw + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(w.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert bad.returncode and b"skill bundle mismatch" in bad.stderr
    profile.write_bytes(raw)
    assert [w.ask(q) for q in old] == prior
    stats["prior"] = len(old)
    trace = sha256()

    def check(q, expected):
        observed = ask(q)
        assert observed == expected, (q, observed, expected)
        trace.update(canonical([q, observed]))

    for owner in [
        "fighter",
        "wizard",
        *sorted(set(data["choices"]) - {"fighter", "wizard"}),
    ]:
        offer = data["choices"][owner]
        for domain, fixed in data["fixed"].items():
            for combo in combinations(offer["allowed"], offer["count"]):
                selected = list(combo)
                q = dict(owner=owner, domain=domain, selected=selected, scores=scores)
                rows = {}
                for skill, (label, short) in data["axes"].items():
                    axis = keys[short]
                    sources = ([domain] if skill in fixed else []) + (
                        [offer["source"]] if skill in selected else []
                    )
                    value = (scores[axis] - 10) // 2 + (2 if sources else 0)
                    rows[skill] = dict(
                        axis=axis, label=label, sources=sources, value=value
                    )
                result = dict(baseline=rows)
                check(q, result)
                if first is None:
                    first = (q, result)
                stats["values"] += len(rows)
                stats["choices"] += 1
                stats["overlaps"] += bool(set(selected) & set(fixed))
        check(dict(q, selected=selected[::-1]), result)
        for change in [
            dict(owner="unknown"),
            dict(domain="unknown"),
            dict(selected=selected[:-1]),
            dict(selected=["other", *selected[1:]]),
            dict(selected=[selected[0]] * len(selected)),
            dict(scores={}),
            dict(scores=dict(scores, constitution=0)),
            dict(scores=dict(scores, strength=True)),
            dict(scores=dict(scores, extra=1)),
            dict(bonus=3),
        ]:
            check(dict(q, **change), invalid)
            stats["refused"] += 1
        stats["transfer"] += owner not in {"fighter", "wizard"}
    assert w.ask(dict(starting_skills=q, **old[0])) == invalid
    w.stop()
    check(*first)
    assert [w.ask(q) for q in old] == prior
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    root = Path(sys.argv[1])
    (root / "observed.json").write_bytes(canonical(run(root)))
