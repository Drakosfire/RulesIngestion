import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_growth_trace():
    root = c.HERE.parent / "foundations"
    actual = json.loads(
        c.verified(
            root / "rank_growth_worker/summary.json",
            "14352fd4bd1dda47ddeb4db688cd7b31c373f475aecd5da164dd940d24e01a71",
        )
    )
    compiled = json.loads((root / "rank_growth/summary.json").read_bytes())
    prev = json.loads((root / "rank_branch_worker/summary.json").read_bytes())
    for field in ("program", "trace"):
        assert actual[field] == compiled[field]
    for field in ("coordinates", "entry", "capacity", "choices", "changes"):
        assert actual[field] == prev[field]
    assert actual["branches"] == prev["trace"]
    assert actual["stats"] == dict(
        single=240,
        paired=25080,
        scores=360,
        rolls=3060,
        holds=12,
        mixed=5,
        unknown=3,
        rejected=15,
        replay=1,
        rollback=1,
        parity=25080,
    )
    assert "growth.rs" in actual["readers"]
