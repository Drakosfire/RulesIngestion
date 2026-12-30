"""Replay first-entry checks against the printed classes, independent of track links."""

from collections import Counter
from hashlib import sha256
from itertools import permutations, product, zip_longest
import json
from pathlib import Path
import sys
from apps.live_control_server.services import attack_worker as w

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_gain_history.host import build, reference, canonical


def run(out):
    w.BUNDLE = out / "bundle"
    book = json.loads((out / "reference.json").read_bytes())
    rules = {key: text.lower() for key, text in book["rules"].items()}
    keys = ["fighter", "wizard"] + sorted(rules.keys() - {"fighter", "wizard"})
    axes = sorted(
        {
            token
            for s in rules.values()
            for token in s.split()
            if token not in ("or", "and")
        }
    )
    assert len(axes) == 5 and len(keys) == 12
    stats = Counter()
    trace = sha256()

    def ask(q):
        reply = w.ask(dict(rank_lookup=q))
        trace.update(canonical([q, reply]))
        return reply

    def query(order, facts=()):
        return dict(
            ranks=sorted(Counter(order).items()),
            total=len(order),
            path=dict(order=order, observations=facts),
        )

    def check(order, facts=()):
        response = ask(query(order, facts))
        expected = []
        entries = []
        for level, key in enumerate(order, 1):
            prior = order[: level - 1]
            local = prior.count(key) + 1
            expected.append([level, key, local, book["bonus"][level - 1]])
            if not prior or local != 1:
                continue
            values = dict(facts).get(level, {})
            checks = {}
            for track in sorted(set(prior + [key])):
                text = rules[track]
                parts = text.replace(" or ", " and ").split(" and ")
                mode = "any" if " or " in text else "all"
                if values:
                    met = any(
                        all(values[k] >= 13 for k in part.split(" and "))
                        for part in text.split(" or ")
                    )
                else:
                    met = None
                checks[track] = dict(mode=mode, fields=parts, met=met)
            verdict = all(c["met"] for c in checks.values()) if values else None
            entries.append(dict(level=level, met=verdict, checks=checks))
        assert response == dict(steps=expected, minimum=13, entries=entries), (
            order,
            response,
            entries,
        )
        return response

    a, b = keys[:2]
    scores = dict(strength=13, dexterity=12, intelligence=13)
    assert check([a, b, a], [[2, scores]])["entries"][0]["met"] is True
    assert (
        check([b, a, a], [[2, dict(scores, intelligence=12)]])["entries"][0]["met"]
        is False
    )
    check([a, a, b])
    # Subsequent classes use exactly the same loaded bundle.
    for owner in keys:
        for rank in range(1, 21):
            check([owner] * rank)
            stats["single"] += 1
            q, changes = build(owner, rank)
            gains = ["fixed"] * (rank - 1)
            reply = w.ask(dict(score_history=dict(q, gains=gains)))
            assert reply["growth"] == reference(
                book["growth"][owner], rank, gains, changes, 17
            )
            stats["prior"] += 1
        stats["transfer"] += int(owner not in keys[:2])
    for a, b in permutations(keys, 2):
        check([a, b])
        stats["unknown"] += 1
        for mask in product((12, 13), repeat=5):
            values = {
                k: v
                for k, v in zip(axes, mask, strict=True)
                if k in rules[a].split() + rules[b].split()
            }
            check([a, b], [[2, values]])
            stats["thresholds"] += 1
        for total in range(2, 21):
            for n in range(1, total):
                left, right = [a] * n, [b] * (total - n)
                check(left + right)
                stats["pairs"] += 1
                check([v for pair in zip_longest(left, right) for v in pair if v])
                stats["interleaved"] += 1
    for a, b, c in permutations(keys, 3):

        def values(tracks, score):
            return {
                k: score for k in axes if any(k in rules[t].split() for t in tracks)
            }

        check([a, b, a, c, b], [[2, values([a, b], 13)], [4, values([a, b, c], 12)]])
        stats["triples"] += 1
    a, b, c = keys[:3]
    order = [a, b, a, c]
    sample = query(order)
    for invalid in [
        dict(sample, total=3),
        dict(sample, scores=scores),
        dict(sample, ranks=[(a, 2), (b, 2)]),
        dict(sample, path=dict(order=[a, b, c], observations=[])),
        dict(sample, path=dict(order=[a, b, a, "missing"], observations=[])),
        *[
            query(order, rows)
            for rows in [
                [[1, scores]],
                [[3, scores]],
                [[5, scores]],
                [[2, scores], [2, scores]],
                [[2, {}]],
                [[2, {"unknown": 12}]],
                [[2, {"strength": True}]],
                [[2, {"strength": 0}]],
                [[2, {"strength": 31}]],
            ]
        ],
    ]:
        assert ask(invalid) == {"status": "invalid"}
        stats["refused"] += 1
    before = ask(sample)
    w.stop()
    assert ask(sample) == before
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
