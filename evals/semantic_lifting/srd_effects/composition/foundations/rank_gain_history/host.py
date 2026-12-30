"""Independent expectations from the printed tables and level order on page 23."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys
from apps.live_control_server.services import attack_worker as w

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_advance_worker.host import step, history, canonical, repeat, axes


def build(owner, level, score=17):
    extras = dict(fighter=[1, 6, 7, 14], rogue=[10], paladin=[2], ranger=[2])
    gains = {}
    picks = []
    for rank in sorted([4, 8, 12, 16, 19] + extras.get(owner, [])):
        if rank > level:
            break
        if rank in (1, 2, 7):
            picks.append(
                step(owner, rank, "feat_defense" if rank == 7 else "feat_archery")
            )
            continue
        amount = 1 if rank == 19 else 2
        picks.append(
            step(
                owner,
                rank,
                "boon_fate" if rank == 19 else repeat,
                {"constitution": amount},
            )
        )
        new = min(30 if rank == 19 else 20, score + amount)
        gains[rank] = new // 2 - score // 2
        score = new
    if level == 20 and owner == "barbarian":
        gains[20] = (min(25, score + 4) // 2) - (score // 2)
    q = history(
        owner,
        level,
        picks,
        branch="champion" if owner == "fighter" and level >= 3 else None,
    )
    return q, gains


def reference(printed, level, gains, changes, score):
    size, fixed = printed
    offset = (score - 10) // 2
    hp = size + offset
    history = []
    held = False
    for rank, method in enumerate(gains, 2):
        if method == "fixed":
            added = fixed + offset
            held |= added < 1
        else:
            added = max(1, method + offset)
        credit = changes.get(rank, 0) * rank
        hp += added + credit
        offset += changes.get(rank, 0)
        history.append([rank, added, credit, hp])
    pools = {str(size): level}
    if held:
        return dict(pools=pools, base=None, hold="fixed_below_minimum")
    return dict(pools=pools, base=hp, history=history)


def run(out):
    w.BUNDLE = out / "bundle"
    trace = sha256()
    stats = Counter()
    values = json.loads((out / "reference.json").read_bytes())
    invalid = {"status": "invalid"}

    def ask(q):
        r = w.ask(dict(score_history=q))
        trace.update(canonical([q, r]))
        return r

    def check(q, methods, changes, score):
        response = ask(dict(q, gains=methods))
        expected = reference(values[q["owner"]], q["level"], methods, changes, score)
        assert response.get("growth") == expected, (q, methods, response, expected)
        return response

    controls = ["fighter", "wizard"]
    order = controls + sorted(values.keys() - set(controls))
    for owner in order:
        faces = values[owner][0]
        for level in range(1, 21):
            q, changes = build(owner, level)
            old = ask(q)
            assert old["eligibility"]["complete"] and "growth" not in old
            stats["prior"] += 1
            rolls = [(i % faces) + 1 for i in range(level - 1)]
            for kind, methods in [
                ("ranks", ["fixed"] * (level - 1)),
                ("rolled", rolls),
                ("mixed", ["fixed" if i % 2 else v for i, v in enumerate(rolls)]),
            ]:
                reply = check(q, methods, changes, 17)
                del reply["growth"]
                assert reply == old
                stats[kind] += 1
            if level == 20 and owner in ("barbarian", "monk"):
                assert old["changes"][-1]["rank"] == 20
                stats["automatic"] += 1
        # First three rolled gains at -1 hit the minimum. Credit applies to all four ranks.
        low, changes = build(owner, 4, 8)
        low["starting"] = dict(
            method="array",
            domain="background_acolyte",
            base=dict(zip(axes, [12, 14, 8, 15, 13, 10], strict=True)),
            delta={k: dict(intelligence=2, wisdom=1).get(k, 0) for k in axes},
        )
        got = check(low, [1, 1, 1], changes, 8)["growth"]
        assert got["base"] == faces + 6 and got["history"][-1][2] == 4
        stats["minimum"] += 1
        # The printed minimum for rolls does not settle an ambiguous fixed gain.
        low, changes = build(owner, 4, 3)
        low["starting"] = dict(
            method="roll",
            domain="background_acolyte",
            rolls=[[1] * 4 for _ in axes],
            base={k: 3 for k in axes},
            delta={k: dict(intelligence=2, wisdom=1).get(k, 0) for k in axes},
        )
        got = check(low, ["fixed", 1, 1], changes, 3)["growth"]
        if got.get("hold"):
            stats["held"] += 1
        if owner not in controls:
            stats["transfer"] += 1
    q, changes = build("wizard", 4)
    for gains in [
        None,
        [],
        [1, 1],
        [1] * 4,
        [0, 1, 1],
        [7, 1, 1],
        [True, 1, 1],
        [1.5, 1, 1],
        ["roll", 1, 1],
        {},
        ["fixed", None, 1],
    ]:
        assert ask(dict(q, gains=gains)) == invalid
        stats["refused"] += 1
    assert ask(dict(q, gains=[1] * 3, steps=[])) == invalid
    stats["refused"] += 1
    before = ask(dict(q, gains=[1] * 3))
    w.stop()
    assert ask(dict(q, gains=[1] * 3)) == before
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
