from itertools import permutations
import pytest
from semantic_lifting.outcomes import link, take, delivery
from semantic_lifting.reviewed import Review


def test_consumers_join_by_role():
    parts = [
        ("entry", 1),
        ("pool", 2),
        ("grant", 3),
        ("retry", 4),
        ("on_repeat_failure", "pool"),
    ]
    for order in permutations(parts):
        assert list(link(order).items()) == sorted(parts)
    for subset in ([0, 1], [0, 2], [0, 1, 2], [0, 2, 3], [0, 1, 2, 3]):
        chosen = [parts[k] for k in subset]
        assert link(chosen) == dict(chosen)
    for bad in ([0], [1], [0, 1, 1], [0, 1, 3], [0, 2, 3, 4], [0, 1, 2, 4]):
        with pytest.raises(Review):
            link(parts[k] for k in bad)


def test_reject_alias_conflict_and_wrong_origin():
    with pytest.raises(Review):
        take({"save": "x", "save_ability": "x"}, "save", "save_ability")
    with pytest.raises(Review):
        delivery({"cone_feet": 5}, {"delivery": "cone"}, {"feet": 50})


def test_exactly_one_structured_clock():
    from semantic_lifting.outcomes import interval

    fixed = {"duration": {"rounds": 3}}
    boundary = {"until": "end_caster_next_turn"}
    assert interval(None, {}, fixed) == {"rounds": 3}
    assert interval(None, dict(boundary), {"duration": None}) == boundary
    with pytest.raises(Review, match="grant clock"):
        interval(None, {}, {"duration": None})
    with pytest.raises(Review, match="grant clock"):
        interval(None, dict(boundary), fixed)


def test_optional_consumers_require_an_explicit_decision():
    from semantic_lifting.outcomes import scope

    providers = {"grant", "retry", "pool"}
    for audience in ("recipient", "unrestricted"):
        for repeat in ("none", "same_formula"):
            facts = dict(audience=audience, repeat_damage=repeat)
            ports = dict(scope(facts, providers))
            assert not facts
            assert ("audience" in ports) == (audience == "recipient")
            assert ("on_repeat_failure" in ports) == (repeat == "same_formula")
    for terms in (
        dict(audience="recipient"),
        dict(repeat_damage="none"),
        dict(audience="all", repeat_damage="none"),
        dict(audience="unrestricted", repeat_damage="sometimes"),
    ):
        with pytest.raises(Review):
            scope(terms, providers)
    assert scope({}, {"pool"}) == []
