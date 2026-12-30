"""Independent table expectations. All identity choices here are test inputs."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import json
import sys
from apps.live_control_server.services import attack_worker as w

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_advance_worker.host import (
    history,
    initial,
    repeat,
    canonical,
    source,
    classes,
)
from rank_feat_worker.host import styles


def entry(rules, held, scores, level):
    checks = {}
    for track in sorted(held):
        text = rules[track].lower()
        fields = text.replace(" or ", " and ").split(" and ")
        met = any(
            all(scores[k] >= 13 for k in group.split(" and "))
            for group in text.split(" or ")
        )
        checks[track] = dict(
            mode="any" if " or " in text else "all", fields=fields, met=met
        )
    return dict(level=level, met=all(v["met"] for v in checks.values()), checks=checks)


def expected(order, book):
    current = Counter()
    scores = initial.copy()
    gains = []
    entries = []
    picks = []
    changed = []
    hp = 0
    growth = []
    pools = Counter()
    available = sorted(styles)
    for at, owner in enumerate(order, 1):
        current[owner] += 1
        rank = current[owner]
        if rank == 1 and at > 1:
            entries.append(entry(book["rules"], current, scores, at))
        size, fixed = book["growth"][owner]
        pools[str(size)] += 1
        old = (scores["constitution"] - 10) // 2
        if at == 1:
            hp = size + old
        else:
            method = {0: size, 1: 1, 2: "fixed"}[at % 3]
            gains.append(method)
            gained = (fixed if method == "fixed" else method) + old
            hp += gained
        extras = dict(fighter=[1, 6, 7, 14], rogue=[10], ranger=[2], paladin=[2])
        if rank in [4, 8, 12, 16, 19] + extras.get(owner, []):
            key = source(owner, rank)
            if rank in (1, 2, 7):
                pick = available.pop(0)
                delta = None
            else:
                pick = "boon_fate" if rank == 19 else repeat
                delta = (
                    {"constitution": 1}
                    if rank == 19
                    else {"strength": 1, "constitution": 1}
                )
                for field, n in delta.items():
                    scores[field] = min(30 if rank == 19 else 20, scores[field] + n)
                changed.append(
                    dict(
                        source=key,
                        rank=at,
                        choice=pick,
                        delta=delta,
                        scores=scores.copy(),
                    )
                )
            picks.append([[key, at, pick, None], delta])
        if at > 1:
            credit = at * ((scores["constitution"] - 10) // 2 - old)
            hp += credit
            growth.append([at, gained, credit, hp])
    path = dict(
        order=order,
        ranks=sorted(current.items()),
        branches=[["fighter", "champion"]] if current["fighter"] >= 3 else [],
    )
    q = history(order[0], len(order), picks, path=path, gains=gains)
    eligibility = dict(
        complete=True,
        obtained=[
            ["background_criminal", 0, "feat_alert", None],
            *[row for row, _ in picks],
        ],
    )
    return q, dict(
        eligibility=eligibility,
        scores=scores,
        modifiers={k: (v - 10) // 2 for k, v in scores.items()},
        entries=entries,
        changes=changed,
        growth=dict(pools=dict(pools), history=growth, base=hp),
    )


def run(out):
    w.BUNDLE = out / "bundle"
    book = json.loads((out / "reference.json").read_bytes())
    assert set(classes) == set(book["rules"]) == set(book["growth"])
    trace = sha256()
    counts = Counter()
    events = Counter()

    def ask(q):
        reply = w.ask(dict(score_history=q))
        trace.update(canonical([q, reply]))
        return reply

    def check(order, kind):
        q, answer = expected(order, book)
        actual = ask(q)
        assert actual == answer, (order, q, actual, answer)
        counts[kind] += 1
        for row in answer["entries"]:
            events["met" if row["met"] else "short"] += 1
        events["changes"] += len(answer["changes"])
        events["credits"] += sum(bool(row[2]) for row in answer["growth"]["history"])
        events["gains"] += len(q["gains"])
        return q, answer

    f, wiz = "fighter", "wizard"
    a, early = check([wiz] * 4 + [f], "controls")
    b, late = check([wiz, f] + [wiz] * 3, "controls")
    assert early["scores"] == late["scores"]
    assert early["entries"][0]["met"] and not late["entries"][0]["met"]
    open_q = dict(a, steps=[])
    del open_q["gains"]
    partial = ask(open_q)
    assert "entries" not in partial and partial["eligibility"]["next"]["id"][1] == 4
    for edit in [
        dict(gains=[7, 1, 1, 1]),
        dict(gains=[1, 1, 1, 11]),
        dict(gains=[1, 1, 1]),
        dict(gains=None),
        dict(steps=[]),
        dict(steps=b["steps"]),
        dict(path=None),
        dict(path=dict(a["path"], order=[wiz] * 5)),
        dict(steps=[[a["steps"][0][0], {"strength": 3}], a["steps"][1]]),
        dict(observations=[[2, {"strength": 13}]]),
    ]:
        assert ask(dict(a, **edit)) == {"status": "invalid"}, edit
        counts["refused"] += 1
    for x, y in permutations(classes, 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                check([x] * i + [y] * j, "pairs")
        check([x, y] * 10, "returns")
    for x, y, z in permutations(classes, 3):
        check([x] * 3 + [y, x, z] + [y] * 3, "triples")
    counts["transfer"] = len(classes) - 2
    w.stop()
    assert ask(a) == early
    w.stop()
    return dict(stats=dict(counts), events=dict(events), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
