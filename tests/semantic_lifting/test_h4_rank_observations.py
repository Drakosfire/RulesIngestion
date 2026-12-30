import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_offered_options():
    root = c.HERE.parent / "foundations"
    report = json.loads(
        c.verified(
            root / "rank_observations/summary.json",
            "e13134cc75f089057f4d3af10fc50afffc32093ab230928c18b6c55e6e076bed",
        )
    )
    prior = json.loads((root / "rank_growth_worker/summary.json").read_bytes())
    assert report["growth"] == prior["trace"]
    assert report["program"] == prior["program"]
    assert {
        k for k in report["readers"] if report["readers"][k] != prior["readers"][k]
    } == {"branches.rs", "progression.rs"}
    assert report["stats"] == dict(
        multi=216,
        options=216,
        paired=25080,
        premature=24,
        rejected=48,
        repeat=1,
        single=240,
        prior=25080,
    )
    index = c.read(c.CATALOG, "id")
    assert len([r for r in index.values() if r["kind"] == "subclass"]) == 12
