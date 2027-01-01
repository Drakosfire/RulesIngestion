"""Compare one observed member with the prior complete menu and actual permission results."""

from collections import Counter
from hashlib import sha256
import runpy
import sys
from pathlib import Path

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_casting_sources/host.py")
)
query, canonical, worker, read = (
    prior[k] for k in ("query", "canonical", "worker", "read")
)


def observe(ranks, owner, key, scores, selected=True, collected=True):
    return query(
        ranks,
        membership=dict(
            source=owner,
            option=key,
            scores=scores,
            selected=selected,
            collected=collected,
        ),
    )


def hold(reason):
    return dict(status="hold", reason=reason)


def run(out):
    legacy = prior["run"](out)
    controls = ["druid", "wizard"]
    axes = read("ranked_offsets")["ports"]["ranked_offsets"]["inputs"]
    labels = read("progression")["ports"]["progression"]["selection"]["labels"]
    ids = set(legacy["by_action"])
    assert len(ids) == 45
    trace = sha256()
    counts = Counter()
    covered = Counter()
    samples = {}
    for owner in controls + sorted(axes.keys() - set(controls)):
        for rank in range(1, 21):
            ranks = [[owner, rank]]
            scores = {axes[owner]: 14}
            menu = query(ranks, selection=True)["sources"][owner]["options"]
            profile = query(ranks, offsets=scores)[owner]
            pools = query(ranks, pools=True)
            bonus = query(ranks)["bonus"]
            for key in sorted(labels):
                _, tier, state = menu.get(key, (None, None, "outside"))
                value = observe(ranks, owner, key, scores)
                counts["full_menu"] += 1
                trace.update(canonical([ranks, key, value]))
                if state not in ("cantrip", "ordinary", "collection"):
                    assert value == hold(state), (ranks, key, state, value)
                    if key in ids:
                        counts["excluded"] += 1
                    continue
                assert value == dict(
                    status="qualified",
                    source=owner,
                    option=key,
                    label=labels[key],
                    tier=tier,
                    basis=state,
                    profile=profile,
                    pools=pools,
                    bonus=bonus,
                ), (owner, key, value)
                counts["observed"] += 1
                assert observe(ranks, owner, key, scores, selected=False) == hold(
                    "selection"
                )
                counts["unobserved"] += 1
                assert observe(ranks, owner, key, {}) == hold("score")
                counts["missing_score"] += 1
                if state == "collection":
                    assert observe(ranks, owner, key, scores, collected=False) == hold(
                        "collection"
                    )
                    counts["without_book"] += 1
                if key in ids:
                    covered[key, owner] += 1
                    samples.setdefault((owner, rank), key)
    # A rank pair shares a total bonus, but neither owner's ceiling changes.
    scores = {axis: 8 + 5 * i for i, axis in enumerate(sorted(set(axes.values())))}
    for owner in sorted(axes):
        for other in sorted(axes.keys() - {owner}):
            for rank in range(1, 20):
                local = [[owner, rank]]
                key = samples[owner, rank]
                one = observe(local, owner, key, scores)
                ranks = local + [[other, 20 - rank]]
                a = observe(ranks, owner, key, scores)
                assert a == observe(ranks[::-1], owner, key, scores)
                assert a == one | dict(
                    bonus=query(ranks)["bonus"],
                    pools=query(ranks, pools=True),
                    profile=query(ranks, offsets=scores)[owner],
                )
                trace.update(canonical([ranks, key, a]))
                counts["mixed"] += 1
    for key, tracks in legacy["by_action"].items():
        for owner, item in tracks.items():
            assert covered.pop((key, owner), 0) == item.get("existing", 0) + item.get(
                "missing", 0
            )
    assert not covered
    worker.stop()
    return dict(legacy=legacy, stats=counts, trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
