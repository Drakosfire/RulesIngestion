import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_unchanged_worker_traces_and_local_choices():
    root = c.HERE.parent / "foundations"
    artifact = c.verified(
        root / "rank_selection_worker/summary.json",
        "85cd500084971dc0f03476c148c1cc4a745aae01b4d425b47c7e4efe1a2adbe4",
    )
    worker = json.loads(artifact)
    prior = json.loads((root / "rank_pool_worker/summary.json").read_bytes())
    source = json.loads((root / "rank_selections/summary.json").read_bytes())
    assert worker["capacity"] == prior["trace"]
    assert worker["coordinates"] == prior["coordinates"]
    assert worker["entry"] == prior["entry"]
    assert worker["trace"] == source["trace"] and worker["program"] == source["program"]
    for k in (
        "ordinary",
        "higher",
        "outside",
        "collection",
        "cantrip",
        "conflicting_classification",
        "missing_row",
        "limits",
        "tiers",
    ):
        assert worker["stats"][k] == source["stats"][k]
    assert worker["stats"]["mixed"] == 3
    assert worker["stats"]["invalid"] == 8
