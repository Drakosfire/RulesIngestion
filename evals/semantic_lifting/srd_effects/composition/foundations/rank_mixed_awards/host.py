"""Independent table expectations. Source names here are test fixtures only."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys
from apps.live_control_server.services import attack_worker as w

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_feat_worker.host import (
    canonical,
    request,
    source,
    origins,
    styles,
    general,
    boons,
    casters,
    alternative,
    classes,
    fixed,
    repeat,
)


def run(out):
    w.BUNDLE = out / "bundle"
    trace = sha256()
    awards = set()
    offered = set()
    refused = 0
    events = Counter()

    def ask(q):
        result = w.ask(dict(elective_choices=q))
        trace.update(canonical([q, result]))
        return result

    def reject(q):
        nonlocal refused
        assert ask(q) == {"status": "invalid"}, q
        refused += 1

    def start(order, **extra):
        counts = Counter(order)
        path = dict(
            ranks=sorted(counts.items()),
            order=order,
            branches=[["fighter", "champion"]] if counts["fighter"] >= 3 else [],
        )
        return request(order[0], len(order), path=path, **extra)

    def inspect(order, branch=False):
        q = start(order)
        held = {"feat_alert"}
        local = Counter()
        for level, owner in enumerate(order, 1):
            local[owner] += 1
            rank = local[owner]
            special = {
                "fighter": [1, 6, 7, 14],
                "rogue": [10],
                "paladin": [2],
                "ranger": [2],
            }
            if rank not in [4, 8, 12, 16, 19] + special.get(owner, []):
                continue
            origin = source(owner, rank)
            awards.add((origin, rank))
            if rank in [1, 2, 7]:
                need = styles - held
                pick = sorted(need)[0]
                alt = alternative.get(owner)
            else:
                q["observations"].append([level, {"strength": 13}])
                alt = None
                need = origins | general
                if local["fighter"] or local["ranger"] >= 2 or local["paladin"] >= 2:
                    need |= styles
                if level >= 19:
                    need |= boons
                    if not casters.intersection(local):
                        need.remove("boon_spell_recall")
                need -= held
                pick = repeat
            value = ask(q)
            row = value["next"]
            assert row["id"] == [origin, level] and row["alternative"] == alt
            assert not row["unresolved"] and set(row["allowed"]) == need, (
                order,
                level,
                need,
                row,
            )
            offered.update(need)
            events["windows"] += 1
            if branch:
                for key in sorted(need):
                    variant = "Cleric" if key == "magic_initiate" else None
                    extra = [origin, level, key, variant]
                    assert (
                        ask(dict(q, chosen=q["chosen"] + [extra]))["obtained"][-1]
                        == extra
                    )
                if alt:
                    extra = [origin, level, alt, None]
                    assert (
                        ask(dict(q, chosen=q["chosen"] + [extra]))["obtained"][-1]
                        == extra
                    )
            if pick != repeat:
                held.add(pick)
            q["chosen"].append([origin, level, pick, None])
        assert ask(q) == dict(
            complete=True,
            obtained=[["background_criminal", 0, "feat_alert", None], *q["chosen"]],
        )
        return q

    # Same levels. The caster feature is available at the fighter award
    # in only one order. Both have reached the aggregate threshold.
    f, wiz = "fighter", "wizard"
    a = inspect([f] * 18 + [wiz, f], True)
    b = inspect([f] * 19 + [wiz], True)
    inspect([wiz] * 15 + [f] * 4, True)
    inspect([wiz] * 4 + [f] + [wiz] * 4, True)
    inspect([f, wiz] * 10, True)

    def last(q, ability):
        return dict(
            q, chosen=q["chosen"][:-1] + [[*q["chosen"][-1][:2], ability, None]]
        )

    assert ask(last(a, "boon_spell_recall"))["complete"]
    reject(last(b, "boon_spell_recall"))
    invalid = dict(a["path"])
    for edit in [
        dict(order=[wiz] + [f] * 19),
        dict(order=[f] * 20),
        dict(ranks=[[f, 20]]),
        dict(branches=[[wiz, "evoker"]]),
        dict(branches=[[f, "champion"]] * 2),
    ]:
        reject(dict(a, path=dict(invalid, **edit)))
    reject(dict(a, level=19))
    reject(dict(a, branch="champion"))
    reject(dict(a, observations=[[2, {"strength": 13}]]))
    reject(dict(a, chosen=a["chosen"][:-1] + [[a["chosen"][-1][0], 19, repeat, None]]))
    pending = ask(
        dict(
            a, path=dict(invalid, branches=[]), chosen=a["chosen"][:3], observations=[]
        )
    )
    assert pending["pending_branch"] == 7

    count = 0
    for x, y in permutations(classes, 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                inspect([x] * i + [y] * j)
                count += 1
    for bg, (key, variant) in fixed.items():
        q = start([wiz, f], background=bg, lineage="human")
        value = ask(q)
        assert value["obtained"] == [[bg, 0, key, variant]]
        awards.add((bg, 0))
        assert value["next"]["id"] == ["human_versatile", 0]
        awards.add(("human_versatile", 0))
        offered.update(value["next"]["allowed"])
    for other in ["paladin", "ranger"]:
        inspect([wiz, other, other], True)
    check = ask(a)
    w.stop()
    assert ask(a) == check
    w.stop()
    return dict(
        stats=dict(
            pairs=count,
            roots=len(offered),
            occurrences=len(awards),
            controls=2,
            transfer=len(classes) - 2,
            refused=refused,
        ),
        events=dict(events),
        trace=trace.hexdigest(),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
