"""Exercise complete source lists against printed-comparison-verified domains."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import runpy
import sys
from apps.live_control_server.services import attack_worker as worker

helpers = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_change_worker/host.py")
)
query, canonical, invalid = (helpers[k] for k in ("query", "canonical", "invalid"))


def run(out):
    worker.BUNDLE = out / "bundle"
    domain = json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
        "progression"
    ]["selection"]
    labels = domain["labels"]
    controls = ["wizard", "sorcerer"]
    stats = Counter()
    trace = sha256()
    for owner in controls + sorted(domain["sources"].keys() - set(controls)):
        stats["controls" if owner in controls else "transfer"] += 1
        src = domain["sources"][owner]
        book = src["requires_collection"]
        for rank in range(1, 21):
            rows = [[owner, rank]]
            menu = query(rows, selection=True)["sources"][owner]
            tier = menu["ceiling"]
            free = sorted(k for k, t in src["options"].items() if not t)
            eligible = sorted(k for k, t in src["options"].items() if 0 < t <= tier)
            a, b = menu["cantrips"], menu["prepared"]
            assert len(eligible) >= b > 0 and len(free) >= a and (a or not free)
            stats.update(limits=1, cantrips=len(free), prepared=len(eligible))
            stats["collection"] += len(eligible) if book else 0

            def make(xs, ys):
                observed = {"selected": ys}
                if book:
                    observed["collection"] = ys[::-1]
                return dict(source=owner, cantrips=xs, prepared=observed)

            def describe(ids):
                return [
                    dict(id=k, label=labels[k], tier=src["options"][k])
                    for k in sorted(ids)
                ]

            def check(xs, ys):
                packet = make(xs, ys)
                result = query(rows, roster=packet)
                assert result == dict(
                    source=owner, cantrips=describe(xs), prepared=describe(ys)
                ), (owner, rank, packet, result)
                trace.update(canonical([rows, packet, result]))
                stats["complete_sets"] += 1
                return result

            def reject(packet, context=rows):
                assert query(context, roster=packet) == invalid, (context, packet)
                stats["refused"] += 1
                trace.update(canonical([context, packet, invalid]))

            xs, ys = free[:a], eligible[:b]
            packet = make(xs, ys)
            expected = check(xs, ys)
            for k in free[a:]:
                check(xs[1:] + [k], ys)
            for k in eligible[b:]:
                check(xs, ys[1:] + [k])
            assert query(rows, roster=make(xs[::-1], ys[::-1])) == expected
            if book:
                assert (
                    query(
                        rows,
                        roster=dict(
                            packet, prepared=dict(selected=ys, collection=eligible)
                        ),
                    )
                    == expected
                )
                for evidence in [
                    dict(selected=ys),
                    dict(selected=ys, collection=ys[1:]),
                    dict(selected=ys, collection=ys + ys),
                ]:
                    reject(dict(packet, prepared=evidence))
            else:
                reject(dict(packet, prepared=dict(selected=ys, collection=ys)))
            reject(dict(packet, source="absent"))
            reject(make(xs, ys[1:]))
            reject(make(xs, ys + [eligible[b]]))
            reject(make(xs, ys[:1] * b))
            if a:
                reject(make(xs[:-1], ys))
                reject(make(xs[:1] * a, ys))
            reject(make([ys[0]] + xs[1:], ys))
            for k in sorted(labels.keys() - set(eligible)):
                reject(make(xs, [k] + ys[1:]))
                stats["excluded"] += 1
            if rank < 20:
                other = next(k for k in controls if k != owner)
                mixed = rows + [[other, 20 - rank]]
                assert (
                    query(mixed, roster=packet)
                    == query(mixed[::-1], roster=packet)
                    == expected
                )
                stats["mixed"] += 1
                higher = sorted(k for k, t in src["options"].items() if t > tier)
                if higher:
                    reject(make(xs, [higher[0]] + ys[1:]), mixed)
                    stats["higher_mixed"] += 1
    worker.stop()
    assert query(rows, roster=packet) == expected
    worker.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
