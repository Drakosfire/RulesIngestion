import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_schedule_replay_preserves_scores_and_coordinates():
    root = c.HERE.parent / "foundations"
    actual = json.loads(
        c.verified(
            root / "rank_pool_worker/summary.json",
            "5983d7ec412abaa1626a679421245edb7a33012f6209efac06f12bf9bf7aeb1b",
        )
    )
    printed = json.loads((root / "rank_pools/summary.json").read_bytes())
    previous = json.loads((root / "rank_entry_worker/summary.json").read_bytes())
    assert (
        actual["program"] == printed["program"] and actual["trace"] == printed["trace"]
    )
    assert (actual["entry"], actual["coordinates"]) == (
        previous["trace"],
        previous["coordinates"],
    )
    assert all(
        actual["stats"][k] == printed["stats"][k]
        for k in ("singles", "pairs", "mixed", "holds", "separate")
    )
    assert actual["stats"]["decisions"] == previous["stats"]["decisions"]
