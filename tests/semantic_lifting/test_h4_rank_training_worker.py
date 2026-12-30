import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_sources_and_historical_replay():
    base = c.HERE.parent / "foundations"
    actual = json.loads(
        c.verified(
            base / "rank_training_worker/summary.json",
            "d597c417c42acb13f26bb0825d61ada401f3c1507ca50e09b5588457a887ebee",
        )
    )
    prior = json.loads((base / "rank_observations/summary.json").read_bytes())
    source = json.loads(
        c.verified(
            base / "rank_training/summary.json",
            "bce0f2735dad8d468af02e688cc3cd5a06ecc97521441fb75693827439d6bebd",
        )
    )
    assert actual["program"] == source["program"]
    assert actual["trace"] == source["trace"]
    assert actual["previous"] == prior["trace"]
    assert actual["readers"].keys() - prior["readers"].keys() == {"training.rs"}
    assert {k for k, v in prior["readers"].items() if actual["readers"][k] != v} == {
        "progression.rs",
        "growth.rs",
    }
    assert actual["stats"] == dict(
        holds=2,
        overlaps=1148,
        paired=25080,
        prior=25080,
        rejected=9,
        repeat=1,
        scores=360,
        single=240,
    )
