import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_runtime_matches_independent_trace():
    d = c.HERE.parent / "foundations"
    actual = json.loads(
        c.verified(
            d / "rank_runtime/summary.json",
            "7724fc486287eb5f5edf1ed6a0316b012ade46b2cf10b5adde5a2508b335cd2c",
        )
    )
    expected = json.loads(
        c.verified(
            d / "rank_axes/summary.json",
            "af61b481dd4f0fb6d5edce2e22f435eebf5092ce7fdb643a4f9deefd8423047d",
        )
    )
    assert (
        actual["program"] == expected["program"]
        and actual["trace"] == expected["trace"]
    )
    assert actual["stats"] == dict(
        singles=240,
        pairs=25080,
        mixed=37,
        thresholds=59,
        providers=71,
        replay=1,
        holds=13,
        pin_refusals=1,
    )
    assert set(actual["reader"]) == {
        "src/bin/attacks.rs",
        "src/bin/attacks/progression.rs",
    }
