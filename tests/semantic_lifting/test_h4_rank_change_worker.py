import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_complete_set_replay():
    root = c.HERE.parent / "foundations"
    proof = json.loads(
        c.verified(
            root / "rank_change_worker/summary.json",
            "b6ea11d3780fcb17ed532bad8cae6133e76370b19a6eb4ec60fd323386e1c2cd",
        )
    )
    parent = json.loads((root / "rank_changes/summary.json").read_bytes())
    prior = json.loads((root / "rank_selection_worker/summary.json").read_bytes())
    assert proof["program"] == parent["program"]
    for field in ["coordinates", "entry", "capacity"]:
        assert proof[field] == prior[field]
    assert proof["choices"] == prior["trace"]
    s = proof["stats"]
    assert s["advance"] == parent["stats"]["advances"] == 152
    assert s["refresh"] == parent["stats"]["rests"] == 160
    assert s["transfer"] == 6 and s["initial"] == s["sources"] == 8
    assert (
        s["covered"]
        == prior["stats"]["ordinary"] + prior["stats"]["collection"]
        == 11188
    )
    assert s["parity"] == prior["stats"]["tiers"] == 54240
    assert s["allowed"] == 6315 and s["over"] == 3945 and s["rejected"] == 3481
    assert (
        s["replay"] == s["rollback"] == 1
        and s["mixed"] == 296
        and s["collection"] == 39
    )
