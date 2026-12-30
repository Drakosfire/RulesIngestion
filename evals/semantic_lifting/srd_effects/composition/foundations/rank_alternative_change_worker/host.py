"""Independent p. 61 expectations. Exercise the frozen transport, including invalid transitions."""

from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import os
import runpy
import sys

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_alternative_worker/host.py")
)
query, canonical, invalid, worker = (
    prior[k] for k in ("query", "canonical", "invalid", "worker")
)
branch = [["ranger", "hunter"]]
first = "hunter_prey_choice"
second = "hunter_defensive_tactics"
cases = [
    (
        first,
        3,
        "Hunter’s Prey",
        {
            "hunter_colossus_slayer": "Colossus Slayer",
            "hunter_horde_breaker": "Horde Breaker",
        },
    ),
    (
        second,
        7,
        "Defensive Tactics",
        {
            "hunter_escape_horde": "Escape the Horde",
            "hunter_multiattack_defense": "Multiattack Defense",
        },
    ),
]
events = {"finish_short_rest": "short_rest", "finish_long_rest": "long_rest"}


def expected(level, selected):
    return {
        k: dict(
            track="ranger",
            owner="hunter",
            title=t,
            rank=n,
            count=1,
            options=options,
            selected=selected.get(k),
            qualified={},
            replace=events,
        )
        for k, n, t, options in cases
        if level >= n
    }


def run(out):
    # Replay the original calls with only the companion replaced in this subprocess.
    os.environ["FCPROGRAM"] = os.environ["HTPROGRAM"]
    legacy = prior["run"](out)
    stats = Counter(events=len(events))
    trace = sha256()

    def check(rows, want, branches=branch, **request):
        args = dict(branches=branches, **request)
        result = query(rows, alternatives=args)
        assert canonical(result) == canonical(want), (rows, args, result, want)
        if want == invalid:
            stats["refused"] += 1
        trace.update(canonical([rows, args, result]))

    # Develop on the first group, then transfer without changing the loaded worker.
    for n in range(1, 21):
        rows = [["ranger", n]]
        stats["ranks"] += 1
        active = [c for c in cases if c[1] <= n]
        check(rows, {}, branches=[], picks=[])
        if n < 3:
            check(rows, invalid, picks=[])
        sets = [
            {c[0]: [v] for c, v in zip(active, seq, strict=True) if v}
            for seq in product(*[[None, *c[3]] for c in active])
        ]
        for a in sets:
            old = sorted(a.items())
            check(rows, expected(n, a), branches=branch if n >= 3 else [], picks=old)
            stats["single"] += 1
            for b in sets:
                new = sorted(b.items(), reverse=True)
                for event, source in events.items():
                    want = invalid
                    if a != b and a.keys() == b.keys():
                        changed = {
                            k: dict(source=source, before=a[k], after=b[k])
                            for k in a
                            if a[k] != b[k]
                        }
                        kind = (
                            "both"
                            if len(changed) > 1
                            else ("control" if first in changed else "transfer")
                        )
                        stats[kind] += 1
                        want = dict(
                            event=event, decisions=expected(n, b), changed=changed
                        )
                    check(rows, want, event=event, before=old, after=new)

    tracks = sorted(
        json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
            "progression"
        ]["tracks"]
    )
    # Changing track order or adding a second class must not advance these clocks.
    for track in tracks:
        if track == "ranger":
            continue
        for n in range(1, 20):
            for m in range(1, 21 - n):
                rows = [["ranger", n], [track, m]]
                extras = {
                    key: dict(
                        track=tr,
                        owner=tr,
                        rank=r,
                        title=title,
                        count=1,
                        options=options,
                        qualified={},
                        selected=None,
                    )
                    for tr, key, title, r, options, *_ in prior["cases"]
                    if track == tr and m >= r
                }
                for pair in (rows, rows[::-1]):
                    check(
                        pair,
                        dict(expected(n, {}), **extras),
                        branches=branch if n >= 3 else [],
                        picks=[],
                    )
                    stats["mixed"] += 1

    rows = [["ranger", 7], ["cleric", 1]]
    before = [[first, ["hunter_horde_breaker"]]]
    after = [[first, ["hunter_colossus_slayer"]]]
    witness = dict(event="finish_short_rest", before=before, after=after)
    for override in [
        dict(event=v) for v in (None, "", "refresh", "short_rest", "finish_watch", True)
    ] + [
        dict(before=before + before),
        dict(after=after + after),
        dict(picks=[]),
        dict(branches=[]),
        dict(branches=branch * 2),
        dict(branches=[["cleric", "hunter"]]),
        dict(after=[[first, ["hunter_escape_horde"]]]),
        dict(after=[[second, ["hunter_colossus_slayer"]]]),
        dict(before=[[first, ["unknown"]]]),
        dict(
            before=before + [["cleric_divine_order", ["cleric_protector"]]],
            after=after + [["cleric_divine_order", ["cleric_thaumaturge"]]],
        ),
    ]:
        check(rows, invalid, **dict(witness, **override))
    check([["ranger", 7]], invalid, before=before, after=after)
    check(
        [["ranger", 6], ["fighter", 10]],
        invalid,
        picks=[[second, ["hunter_escape_horde"]]],
    )
    worker.stop()
    check([["ranger", 7]], expected(7, {}), picks=[])
    worker.stop()
    return dict(legacy=legacy, trace=trace.hexdigest(), stats=dict(stats))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
