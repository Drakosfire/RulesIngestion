"""Generate sets independently from the printed windows and frozen candidate port."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import shutil
import sys

from apps.live_control_server.services import attack_worker as worker

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_selection_worker/host.py")
)
canonical = prior["canonical"]
invalid = {"status": "invalid"}


def query(rows, **fields):
    return worker.ask(
        dict(rank_lookup=dict(ranks=rows, total=sum(r for _, r in rows), **fields))
    )


def run(out):
    windows = json.loads(Path(os.environ["CHWINDOWS"]).read_bytes())
    selection = json.loads(Path(os.environ["SPROGRAM"]).read_bytes())["ports"][
        "progression"
    ]["selection"]
    sources = selection["sources"]
    a = [["bard", 1]]
    assert query(a, windows=True) == invalid
    worker.stop()
    worker.BUNDLE = out / "bundle"
    trace = sha256()
    counts = Counter(rollback=1, transfer=len(sources) - 2, sources=len(sources))
    policies = {}
    domains = {}
    for owner in sorted(sources):
        for rank in range(1, 21):
            rows = [[owner, rank]]
            p = query(rows, windows=True)
            assert set(p) == {owner}
            assert policies.setdefault(owner, p[owner]) == p[owner]
            choices = prior["query"](rows)["sources"][owner]
            available = sorted(
                (tier, k)
                for k, (_, tier, s) in choices["options"].items()
                if s in ("collection", "ordinary")
            )
            domains[owner, rank] = [k for _, k in available]

    for owner, rank, event, old, new, limit in windows:
        rows = [[owner, rank]]
        collection = sources[owner]["requires_collection"]
        current = domains[owner, rank]
        old_domain = domains[owner, rank - int(event == "advance")]
        base = old_domain[:old]
        assert len(base) == old and len(current) > new and set(base) <= set(current)
        policy = policies[owner]
        assert policy["event"] in ("advance", "refresh") and policy["limit"] in (
            "all",
            "one",
        )
        assert (
            0 if event != policy["event"] else old if policy["limit"] == "all" else 1
        ) == limit

        def observed(ids):
            return dict(selected=ids, **({"collection": ids} if collection else {}))

        def check(chosen):
            q = dict(
                source=owner,
                moment=event,
                before=observed(base),
                after=observed(chosen),
            )
            result = query(rows, proposal=q)
            removed = len(set(base) - set(chosen))
            expected = dict(
                allowance=limit,
                removed=removed,
                growth=new - old,
                within_limit=removed <= limit,
            )
            assert result == expected, (owner, rank, event, result, expected)
            counts["allowed" if result["within_limit"] else "over"] += 1
            trace.update(canonical([rows, event, chosen, result]))
            return q

        counts[event] += 1
        q = check(current[:new][::-1])
        # Include the exact limit, one too many and maximal turnover where feasible.
        for n in sorted({1, limit, limit + 1, min(old, len(current) - new)}):
            if 0 < n <= old and n + new <= len(current):
                check(current[n : n + new])
        if event == "refresh":
            # Cover every option at this rank in a complete proposed set.
            for k in current[new:]:
                check(current[: new - 1] + [k])
            counts["covered"] += len(current)
            if rank == 1:
                start = dict(
                    source=owner, moment="initial", after=observed(current[:new])
                )
                assert query(rows, proposal=start) == dict(
                    within_limit=True, removed=0, growth=new, allowance=0
                )
                counts["initial"] += 1
        wrong = next(
            k for k in sorted(selection["labels"]) if k not in sources[owner]["options"]
        )
        errors = [
            dict(after=observed(current[: new - 1])),
            dict(after=observed([wrong] + current[1:new])),
            dict(after=observed([current[1]] + current[1:new])),
            dict(source="absent"),
            dict(before=None),
            dict(moment="initial"),
        ]
        for k in sorted(sources[owner]["holds"]):
            errors.append(dict(after=observed([k] + current[1:new])))
        inappropriate = {
            tier: k for k, tier in sources[owner]["options"].items() if k not in current
        }
        errors.extend(
            dict(after=observed([k] + current[1:new])) for k in inappropriate.values()
        )
        if collection:
            errors.extend(
                [
                    dict(after=dict(selected=current[:new])),
                    dict(before=dict(selected=base, collection=base[1:])),
                ]
            )
            counts["collection"] += 1
        for fault in errors:
            assert query(rows, proposal={**q, **fault}) == invalid, (
                owner,
                rank,
                event,
                fault,
            )
            counts["rejected"] += 1
        if rank < 20:
            pair = rows + [[next(k for k in sorted(sources) if k != owner), 1]]
            assert (
                query(pair, proposal=q)
                == query(rows, proposal=q)
                == query(pair[::-1], proposal=q)
            )
            counts["mixed"] += 1
    sample = query(a, windows=True)
    worker.stop()
    assert query(a, windows=True) == sample
    worker.stop()
    counts["replay"] += 1
    rollback = out / "old-pool"
    shutil.copytree(out / "empty", rollback)
    shutil.copyfile(os.environ["POOLPROGRAM"], rollback / "progression.json")
    worker.BUNDLE = rollback
    return dict(
        stats=dict(counts), trace=trace.hexdigest(), prior=prior["compare"](out)
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    target = Path(sys.argv[1])
    (target / "observed.json").write_bytes(canonical(run(target)))
