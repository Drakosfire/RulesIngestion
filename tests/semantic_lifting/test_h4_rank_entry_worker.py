import json

from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_worker_matches_both_oracles():
    root = c.HERE.parent / "foundations"
    proof = json.loads(
        c.verified(
            root / "rank_entry_worker/summary.json",
            "30477cffbb56fd8869a962978738f50e2a083c2ae78de81528569b34841ff016",
        )
    )
    oracle = json.loads((root / "rank_entry/summary.json").read_bytes())
    assert proof["trace"] == oracle["trace"]
    assert proof["program"] == oracle["program"]
    assert (
        proof["coordinates"]
        == json.loads((root / "rank_runtime/summary.json").read_bytes())["trace"]
    )
    assert proof["stats"] == dict(
        calls=4094 * 32,
        decisions=12 * 2047 * 32,
        subsets=12 * 2047,
        unknown=6,
        invalid=10,
        parity=240 + 25080 + 59,
        refused=2,
        replay=1,
    )
