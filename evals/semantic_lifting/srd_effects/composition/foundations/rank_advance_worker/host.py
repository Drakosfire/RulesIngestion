"""Independent expectations for the installed score timeline."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import os
import sys
import subprocess
from apps.live_control_server.services import attack_worker as w

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_feat_worker.host import (
    classes,
    source,
    repeat,
    boons,
    canonical,
    request,
)

axes = "strength dexterity constitution intelligence wisdom charisma".split()
base = dict(zip(axes, [12, 8, 15, 14, 10, 13]))
start = dict(
    domain="background_criminal",
    method="array",
    base=base,
    delta={k: dict(constitution=2, intelligence=1).get(k, 0) for k in axes},
)
initial = {k: v + start["delta"][k] for k, v in base.items()}


def step(owner, rank, key, delta=None):
    return [[source(owner, rank), rank, key, None], delta]


def history(owner, level, steps, **kw):
    return dict(owner=owner, level=level, steps=steps, starting=start, **kw)


def run(out):
    w.BUNDLE = out / "bundle"
    trace = sha256()
    stats = Counter()
    core = dict(
        owner="fighter",
        selected=["skill_athletics", "skill_insight"],
        domain="background_soldier",
        scores=initial,
    )
    old = [
        dict(rank_lookup=dict(ranks=[["fighter", 1]], total=1)),
        dict(starting_scores=start),
        dict(starting_skills=core),
        dict(training_grants=dict(core=core, level=1, chosen=[], electives=[])),
        dict(elective_choices=request()),
    ]
    prior = [w.ask(q) for q in old]
    assert (
        prior[0]["bonus"] == 2
        and prior[1]["scores"] == initial
        and prior[-1]["next"]["id"][1] == 1
    )
    assert all(len(v["baseline"]) == 18 for v in prior[2:4])
    invalid = {"status": "invalid"}
    assert w.ask(dict(score_history=history("wizard", 1, []))) == invalid
    w.stop()
    profile = w.BUNDLE / "advances.json"
    raw = Path(os.environ["AXPROGRAM"]).read_bytes()
    profile.write_bytes(raw + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(w.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert bad.returncode and b"advances bundle mismatch" in bad.stderr
    profile.write_bytes(raw)
    assert [w.ask(q) for q in old] == prior
    stats["prior"] = len(old)

    def ask(q):
        result = w.ask(dict(score_history=q))
        trace.update(canonical([q, result]))
        return result

    def reject(q):
        assert ask(q) == invalid, q
        stats["refused"] += 1

    def check(q, scores):
        result = ask(q)
        assert result.get("scores") == scores, (q, result, scores)
        assert result["modifiers"] == {k: (v - 10) // 2 for k, v in scores.items()}
        assert set(result["eligibility"]) == {"complete", "obtained"}, result[
            "eligibility"
        ]
        assert result["eligibility"]["complete"]
        return result["changes"]

    fixed = {"barbarian": ("strength", "constitution"), "monk": ("dexterity", "wisdom")}
    observed = set()
    selected = set()
    for owner in classes:
        ranks = [4, 8, 12, 16, 19] + dict(
            fighter=[1, 6, 7, 14], rogue=[10], paladin=[2], ranger=[2]
        ).get(owner, [])
        for level in range(1, 21):
            picks = []
            scores = initial.copy()
            expected = []
            for rank in sorted(r for r in ranks if r <= level):
                if rank in (1, 2, 7):
                    picks.append(
                        step(
                            owner, rank, "feat_archery" if rank < 7 else "feat_defense"
                        )
                    )
                    continue
                key = repeat if rank != 19 else "boon_fate"
                delta = 2 if rank != 19 else 1
                picks.append(step(owner, rank, key, dict(constitution=delta)))
                scores["constitution"] = min(
                    20 if rank != 19 else 30, scores["constitution"] + delta
                )
                expected.append((rank, scores.copy()))
                selected.add(key)
            if level == 20 and owner in fixed:
                for k in fixed[owner]:
                    scores[k] = min(25, scores[k] + 4)
                expected.append((level, scores.copy()))
                observed.add(owner)
            changes = check(
                history(
                    owner,
                    level,
                    picks,
                    branch="champion" if owner == "fighter" and level >= 3 else None,
                ),
                scores,
            )
            assert [(r["rank"], r["scores"]) for r in changes] == expected
            stats["ranks"] += 1

    for k in axes:
        for delta in [{k: 2}] + [{k: 1, j: 1} for j in axes if j > k]:
            check(
                history("wizard", 4, [step("wizard", 4, repeat, delta)]),
                {a: n + delta.get(a, 0) for a, n in initial.items()},
            )
            stats["splits"] += 1
    assert stats["splits"] == 21
    # The earlier grant changes eligibility. The Grappler grant cannot bootstrap itself.
    lift = step("wizard", 4, repeat, dict(strength=1, wisdom=1))
    lock = "feat_grappler"
    assert lock not in ask(history("wizard", 4, []))["eligibility"]["next"]["allowed"]
    reject(history("wizard", 4, [step("wizard", 4, lock, dict(strength=1))]))
    assert lock in ask(history("wizard", 8, [lift]))["eligibility"]["next"]["allowed"]
    for k in axes:
        q = history("wizard", 8, [lift, step("wizard", 8, lock, {k: 1})])
        if k not in ("strength", "dexterity"):
            reject(q)
        else:
            after = dict(initial, strength=13, wisdom=11)
            after[k] += 1
            check(q, after)
            selected.add(lock)
            stats["ordering"] += 1
    prefix = [step("wizard", i, repeat, dict(strength=2)) for i in [4, 8, 12, 16]]
    for key in sorted(boons):
        allowed = {
            "boon_irresistible_offense": axes[:2],
            "boon_spell_recall": axes[3:],
        }.get(key, axes)
        for k in axes:
            q = history("wizard", 19, [*prefix, step("wizard", 19, key, {k: 1})])
            if k in allowed:
                after = dict(initial, strength=20)
                after[k] += 1
                check(q, after)
                selected.add(key)
                stats["boon_axes"] += 1
            else:
                reject(q)
    for delta in [
        None,
        {},
        dict(strength=3),
        dict(wisdom=1),
        dict(speed=2),
        dict(dexterity=0, strength=2),
    ]:
        reject(history("wizard", 4, [step("wizard", 4, repeat, delta)]))
    reject(
        history("fighter", 1, [step("fighter", 1, "feat_archery", dict(strength=2))])
    )
    reject(history("wizard", 8, [lift, lift]))
    reject(history("wizard", 4, [], observations=[[4, dict(strength=20)]]))
    reject(
        dict(
            history("wizard", 4, []), starting=dict(start, base=dict(base, strength=19))
        )
    )
    assert w.ask(dict(score_history=history("wizard", 1, []), **old[0])) == invalid
    stats.update(
        dict(
            fixed=len(observed),
            selectable=len(selected),
            transfer=len(observed) + len(selected) - 2,
        )
    )
    w.stop()
    assert [w.ask(q) for q in old] == prior
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
