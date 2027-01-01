"""Retain a single source witness across the entire comparison, including rank growth."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import os, runpy, sys

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_option_worker/host.py")
)
query, canonical, invalid, worker = (
    prior[k] for k in ("query", "canonical", "invalid", "worker")
)


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = out / "bundle"
    stats = Counter()
    trace = sha256()
    cases = {}

    def read(rows, context):
        answer = query(rows, contributions=context)
        trace.update(canonical([rows, context, answer]))
        return answer

    def reject(rows, context):
        assert read(rows, context) == invalid, context
        stats["refused"] += 1

    for owner, group, choice, alternative, size, initial in [
        (
            "cleric",
            "cleric_divine_order",
            "cleric_thaumaturge",
            "cleric_protector",
            7,
            3,
        ),
        ("druid", "druid_primal_order", "druid_magician", "druid_warden", 11, 2),
    ]:

        def count(rank):
            return initial + 1 + int(rank >= 4) + int(rank >= 10)

        picks = [[group, [choice]]]
        for rank in range(1, 21):
            rows = [[owner, rank]]
            base = query(rows, selection=True)["sources"][owner]
            free = sorted(k for k, v in base["options"].items() if v[2] == "cantrip")
            assert len(free) == size and base["cantrips"] + 1 == count(rank)
            stats["ranks"] += 1
            for moment in ["refresh", "advance"] if rank > 1 else ["refresh"]:
                advance = int(moment == "advance")
                old, new = count(rank - advance), count(rank)
                growth = new - old
                stats["growth"] += growth
                stats["advances" if advance else "refreshes"] += 1
                # Rotate through every membership, with reversals, growth, one
                # exchange and every feasible larger exchange cardinality.
                for i in range(size):
                    ring = free[i:] + free[:i]
                    before = ring[:old]
                    if not advance:
                        stats["members"] += 1
                    for removed in range(min(old, size - new) + 1):
                        after = list(reversed(ring[removed : removed + new]))
                        proposal = dict(
                            source=owner,
                            moment=moment,
                            before=dict(selected=before),
                            after=dict(selected=after),
                        )
                        context = dict(
                            picks=picks,
                            branches=[],
                            scores={},
                            retained_change=proposal,
                        )
                        expected = dict(
                            allowance=advance,
                            removed=removed,
                            growth=growth,
                            within_limit=removed <= advance,
                        )
                        assert read(rows, context) == expected, (
                            rows,
                            context,
                            expected,
                        )
                        stats["allowed" if removed <= advance else "over"] += 1
                        if i == 0 and removed == 0:
                            cases[owner, rank, moment] = (context, expected)
                            assert query(rows, free_proposal=proposal) == invalid
                            for change in [
                                dict(picks=[]),
                                dict(picks=picks + picks),
                                dict(picks=[[group, [alternative]]]),
                                dict(scores={"wisdom": 16}),
                                dict(branches=[[owner, "unknown"]]),
                                dict(
                                    roster=dict(
                                        source=owner,
                                        cantrips=before,
                                        prepared=dict(selected=[]),
                                    )
                                ),
                            ]:
                                reject(rows, context | change)
                            for bad in [
                                dict(before=None),
                                dict(before=dict(selected=before[:-1])),
                                dict(after=dict(selected=after + [after[0]])),
                                dict(after=dict(selected=["unknown"] + after[1:])),
                                dict(after=dict(selected=after, collection=[])),
                                dict(source="unknown"),
                                dict(moment="initial", before=None),
                            ]:
                                reject(
                                    rows, context | dict(retained_change=proposal | bad)
                                )
            if rank == 1:
                context, _ = cases[owner, rank, "refresh"]
                reject(
                    rows,
                    context
                    | dict(
                        retained_change=context["retained_change"]
                        | dict(moment="advance")
                    ),
                )
    for a in range(1, 20):
        for b in range(1, 21 - a):
            rows = [["cleric", a], ["druid", b]]
            for owner, rank in rows:
                context, expected = cases[
                    owner, rank, "advance" if rank > 1 else "refresh"
                ]
                assert read(rows, context) == read(rows[::-1], context) == expected
                foreign = "cleric" if owner == "druid" else "druid"
                reject(
                    rows,
                    context
                    | dict(
                        picks=cases[foreign, dict(rows)[foreign], "refresh"][0]["picks"]
                    ),
                )
                stats["mixed"] += 1
    worker.stop()
    return dict(legacy=legacy, trace=trace.hexdigest(), stats=dict(stats))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
