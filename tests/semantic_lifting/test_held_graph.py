import pytest
from collections import Counter
from evals.semantic_lifting.srd_effects.composition.held import overlay, run
from semantic_lifting.srd_program import Slice, Review
from semantic_lifting.reviewed import digest


def test_population_and_non_interference():
    complete, partial, held = run.inventory()
    proposals = overlay.proposals()
    assert proposals.keys() == held and not ((complete | partial) & held)
    assert len({r["owner"] for r in proposals.values()}) == 282
    pins = run.json.loads((run.HERE / "plan.json").read_bytes())["freeze"]
    for p in [
        run.HERE / x for x in ["overlay.py", "assertions.psv", "links.json", "run.py"]
    ]:
        assert digest(p.read_bytes()) == pins[p.name]
    assert (
        Counter(overlay.fact(r["fact"])[0] for r in proposals.values())["base_targets"]
        == 4
    )


def test_ownership_and_collision():
    node = {"mechanics": {"dice": 2}}
    assert overlay.assign(node, "mechanics", {"range": 5})["mechanics"] == {
        "dice": 2,
        "range": 5,
    }
    with pytest.raises(Review, match="overwrite"):
        overlay.assign(node, "mechanics", {"dice": 4})
    assert node == {"mechanics": {"dice": 2}}


def test_shared_locator_never_reassigns_another_owner():
    units = {"original": "alpha beta"}
    loc = "pdf:edition:1:" + digest(b"alpha")
    joins = {loc: dict(unit="original", owner="spell", start=0, stop=1, title=None)}
    edges = [
        dict(predicate="supported_by", object=loc, subject=s)
        for s in ("other", "spell")
    ]
    g = Slice({}, edges, {"original": {}})
    with pytest.raises(Review, match="lost join"):
        overlay.bind(g, units, joins, {"spell"})
    with pytest.raises(Review, match="wrong span"):
        overlay.bind(g, {"original": "changed"}, joins, {"spell"})
    with pytest.raises(Review, match="invalid join"):
        overlay.bind(g, units, joins, {"other"})


def test_exact_protection_includes_partial_and_proof():
    ref = {"a": {"proof": [1]}}
    run.protect(ref, ref, {"p": 1}, {"p": 1}, {"p"})
    with pytest.raises(Review, match="prior proof"):
        run.protect({"a": {"proof": [True]}}, ref, {}, {}, set())
    with pytest.raises(Review, match="partial changed"):
        run.protect(ref, ref, {"p": 1}, {"p": 2}, {"p"})
