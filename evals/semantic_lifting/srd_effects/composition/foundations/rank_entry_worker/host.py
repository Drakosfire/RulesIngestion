"""Run the two immutable programs and encode only actual worker judgments."""

import json
import runpy
import sys
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

from apps.live_control_server.services import attack_worker as worker

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_runtime/host.py")
)
canonical = prior["canonical"]


def compare(out, *, prior_entry=False):
    old_bundle = worker.BUNDLE
    # Reuse the old missing-program control against a private stripped bundle.
    worker.BUNDLE = out / "empty"
    older = prior["run"](out / "previous")
    worker.BUNDLE = out / "empty"
    current = prior["run"](out)
    assert older == current
    invalid = {"status": "invalid"}
    sample = dict(ranks=[["fighter", 1]], total=1, scores={})
    worker.BUNDLE = old_bundle
    early = worker.ask(dict(rank_lookup=sample))
    if prior_entry:
        assert len(early["candidates"]) == 11
        assert (
            worker.ask(
                dict(rank_lookup=dict(ranks=sample["ranks"], total=1, pools=True))
            )
            == invalid
        )
    else:
        assert early == invalid
    worker.stop()
    worker.BUNDLE = out / "bundle"
    program = json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
        "progression"
    ]
    groups = program["entry"]["clauses"]
    names = sorted(groups)
    fields = sorted({key for g in groups.values() for key in g["fields"]})
    masks = [
        dict(zip(fields, v, strict=True)) for v in product((12, 13), repeat=len(fields))
    ]
    assert (len(names), len(fields), len(masks)) == (12, 5, 32)

    def query(held, scores):
        data = dict(ranks=[[key, 1] for key in held], total=len(held), scores=scores)
        return worker.ask({"rank_lookup": data})

    unknown = query(["fighter"], {})
    assert all(v is None for v in unknown["candidates"].values())
    assert len(unknown["candidates"]) == 11
    for key, score, expected in [
        ("strength", 13, True),
        ("strength", 12, None),
        ("dexterity", 13, True),
    ]:
        response = query(["fighter"], {key: score})
        assert response["checks"]["fighter"]["met"] is expected
    assert query(["monk"], {"wisdom": 12})["candidates"]["fighter"] is False
    assert query(["monk"], {"wisdom": 13})["candidates"]["fighter"] is None
    capped = worker.ask(
        dict(rank_lookup=dict(sample, ranks=[["fighter", 20]], total=20))
    )
    assert capped["at_cap"] is True and capped["candidates"] == {}
    assert query(names, masks[-1])["candidates"] == {}
    faults = [
        dict(sample, scores=x)
        for x in [None, [], {"wisdom": True}, {"wisdom": "13"}, {"strength": 13.5}]
    ] + [
        dict(sample, ranks=[], total=0),
        dict(sample, total=2),
        dict(sample, permission=True),
        dict(sample, ranks=[["missing", 1]]),
        dict(sample, ranks=sample["ranks"] * 2, total=2),
    ]
    for data in faults:
        assert worker.ask(dict(rank_lookup=data)) == invalid

    vectors = {}
    calls = decisions = 0
    for n in range(1, len(names)):
        for held in combinations(names, n):
            want = set(names).difference(held)
            for i, scores in enumerate(masks):
                result = query(held, scores)
                calls += 1
                assert result["at_cap"] is False and result["minimum"] == 13
                assert result["checks"].keys() == groups.keys()
                candidates = result["candidates"]
                assert candidates.keys() == want
                for key, value in candidates.items():
                    assert type(value) is bool
                    vectors[key, held] = vectors.get((key, held), 0) | (int(value) << i)
                    decisions += 1
    before = query(names[:3], masks[-1])
    worker.stop()
    assert before == query(names[2::-1], masks[-1])
    worker.stop()
    ordered = sorted(vectors, key=lambda pair: (pair[0], len(pair[1]), pair[1]))
    raw = [fields, [[k, list(s), vectors[k, s]] for k, s in ordered]]
    return dict(
        trace=sha256(canonical(raw)).hexdigest(),
        coordinates=current,
        stats=dict(
            calls=calls,
            decisions=decisions,
            subsets=len(ordered),
            unknown=6,
            invalid=len(faults),
            replay=1,
            refused=2,
            parity=current["singles"] + current["pairs"] + current["thresholds"],
        ),
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    root = Path(sys.argv[1])
    (root / "observed.json").write_bytes(canonical(compare(root)))
