"""Exercise each earned option through the unmodified Buddy transport."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import os
import runpy
import subprocess
import sys

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_mastery_worker/host.py")
)
query, canonical, invalid, worker = (
    prior[k] for k in ("query", "canonical", "invalid", "worker")
)


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = out / "bundle"
    path = worker.BUNDLE / "option_contributions.json"
    trace = sha256()
    stats = Counter()

    def ask(rows, picks, **fields):
        msg = dict(branches=[], picks=picks, scores={})
        msg.update(fields)
        answer = query(rows, contributions=msg)
        trace.update(canonical([rows, msg, answer]))
        return answer

    def reject(*args, **kw):
        assert ask(*args, **kw) == invalid, (args, kw)
        stats["refused"] += 1

    reject([["cleric", 1]], [])
    worker.stop()
    raw = Path(os.environ["OCPROGRAM"]).read_bytes()
    path.write_bytes(raw + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert bad.returncode and b"option contributions bundle mismatch" in bad.stderr, (
        bad.stderr
    )
    stats["refused"] += 1
    path.write_bytes(raw)
    profile = json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
        "progression"
    ]
    scale = profile["growth"]["modifiers"]
    assert scale == [(i - 10) // 2 for i in range(1, 31)]
    empty = dict(limits={}, effects={})
    all_picks = []
    qualified = {}
    for owner, group, key, other, second in [
        (
            "cleric",
            "cleric_divine_order",
            "cleric_thaumaturge",
            "cleric_protector",
            "skill_religion",
        ),
        (
            "druid",
            "druid_primal_order",
            "druid_magician",
            "druid_warden",
            "skill_nature",
        ),
    ]:
        picks = [[group, [key]]]
        all_picks.extend(picks)
        for rank in range(1, 21):
            rows = [[owner, rank]]
            base = query(rows, selection=True)["sources"][owner]
            amount = base["cantrips"] + 1
            assert ask(rows, []) == ask(rows, [[group, [other]]]) == empty
            for score in [None, *range(1, len(scale) + 1)]:
                got = ask(
                    rows, picks, scores={} if score is None else {"wisdom": score}
                )
                expected = dict(
                    group=group,
                    track=owner,
                    amount=1,
                    check=dict(
                        axis="intelligence",
                        modifier="wisdom",
                        skills=["skill_arcana", second],
                        minimum=1,
                        bonus=None if score is None else max(1, scale[score - 1]),
                    ),
                )
                assert got == dict(limits={owner: amount}, effects={key: expected}), (
                    rows,
                    got,
                )
                stats["checks"] += 1
                if score is None:
                    qualified[owner, rank] = got
            stats["ranks"] += 1
            free = sorted(k for k, v in base["options"].items() if v[2] == "cantrip")
            spells = sorted(
                k for k, v in base["options"].items() if v[2] == "ordinary"
            )[: base["prepared"]]

            def describe(ids):
                return [
                    dict(id=k, label=base["options"][k][0], tier=base["options"][k][1])
                    for k in sorted(ids)
                ]

            def roster(ids):
                return dict(source=owner, cantrips=ids, prepared=dict(selected=spells))

            for n in range(len(free)):
                ids = (free[n:] + free[:n])[:amount]
                assert ask(rows, picks, roster=roster(ids)) == dict(
                    source=owner, cantrips=describe(ids), prepared=describe(spells)
                )
                stats["members"] += 1
            reject(rows, picks, roster=roster(ids[:-1]))
            reject(rows, picks, roster=roster(ids[:-1] + ids[:1]))
            reject(rows, [], roster=roster(ids))
            reject(rows, picks + picks)
            reject(rows, picks, scores={"wisdom": 0})
            reject(rows, picks, scores={"wisdom": len(scale) + 1})
            assert query(rows, roster=roster(ids)) == invalid
            assert query(rows, selection=True)["sources"][owner] == base
    for a in range(1, 20):
        for b in range(1, 21 - a):
            rows = [["cleric", a], ["druid", b]]
            left = qualified["cleric", a]
            right = qualified["druid", b]
            expected = {k: left[k] | right[k] for k in left}
            assert ask(rows, all_picks) == ask(rows[::-1], all_picks[::-1]) == expected
            assert ask(rows, all_picks[:1]) == left
            assert ask(rows, all_picks[1:]) == right
            stats["pairs"] += 1
    reject([["cleric", 1]], all_picks)
    reject(rows, all_picks, scores={"unknown": 1})
    worker.stop()
    return dict(legacy=legacy, trace=trace.hexdigest(), stats=dict(stats))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
