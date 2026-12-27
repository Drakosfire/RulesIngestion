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
