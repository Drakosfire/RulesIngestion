import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_sources_and_historical_replay():
    base = c.HERE.parent / "foundations"
    actual = json.loads(
        c.verified(
            base / "rank_allowance_worker/summary.json",
            "3dc7f7c330136d30af47c45e7f5efafbe4cbc6795a2768db6f3f80ca3444401c",
        )
    )
    prior = json.loads((base / "rank_training_worker/summary.json").read_bytes())
    source = json.loads(
        c.verified(
            base / "rank_allowances/summary.json",
            "0b71cd452041243d0c7ee9f49e6fbfdc651aff78fcc9941e5ee893e5faecfd6d",
        )
    )
    assert actual["program"] == source["program"]
    assert actual["trace"] == source["trace"]
    assert actual["previous"] == prior["trace"]
    assert actual["readers"].keys() - prior["readers"].keys() == {"allowances.rs"}
    assert {k for k, v in prior["readers"].items() if actual["readers"][k] != v} == {
        "progression.rs",
    }
    assert actual["stats"] == dict(
        absent=6,
        overlaps=272,
        paired=25080,
        prior=25080,
        rejected=10,
        repeat=1,
        single=240,
    )
