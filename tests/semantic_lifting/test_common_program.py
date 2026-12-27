import pytest
from semantic_lifting.common_program import combine, runtime_terms
from semantic_lifting.reviewed import Review


def test_overlapping_sources_must_agree():
    a = dict(save=dict(pool=dict(count=1)))
    assert combine(a, dict(save=dict(pool=dict(sides=8))))["save"]["pool"] == dict(
        count=1, sides=8
    )
    for conflict in (True, 2, None, "1"):
        with pytest.raises(Review):
            combine(a, dict(save=dict(pool=dict(count=conflict))))


def test_remove_and_restore_are_independent():
    spec = dict(op="end_conditions", removal={"mode": "one"}, target="single")

    def lower(**kw):
        return runtime_terms(dict(steps=[dict(spec, **kw)]))["ports"]["automatic"]

    assert set(lower()) == {"remove"}
    assert set(lower(flat=9, policy={"cap": "maximum_hp"})) == {"remove", "restore"}
    with pytest.raises(Review):
        lower(invented=True)


def test_unbound_outcomes_refuse():
    with pytest.raises(Review):
        runtime_terms(dict(steps=[dict(op="unknown", target="single")]))
