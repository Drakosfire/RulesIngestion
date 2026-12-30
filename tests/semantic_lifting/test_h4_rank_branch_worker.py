import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_conditional_trace():
    root = c.HERE.parent / "foundations"
    actual = json.loads(
        c.verified(
            root / "rank_branch_worker/summary.json",
            "0d564649f7e847932f955b0e012ef82c92b010ac63de93999a2673f359197ecb",
        )
    )
    compiled = json.loads((root / "rank_branches/summary.json").read_bytes())
    prev = json.loads((root / "rank_change_worker/summary.json").read_bytes())
    for field in ("program", "trace"):
        assert actual[field] == compiled[field]
    for field in ("coordinates", "entry", "capacity", "choices"):
        assert actual[field] == prev[field]
    assert actual["changes"] == prev["trace"]
    assert actual["stats"] == dict(
        controls=2,
        transfer=10,
        pairs=25080,
        selected=216,
        unresolved=216,
        premature=24,
        rejected=60,
        rollback=1,
        replay=1,
        parity=11188,
    )
    assert "branches.rs" in actual["readers"]
