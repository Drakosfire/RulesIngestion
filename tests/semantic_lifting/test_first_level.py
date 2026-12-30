import pytest
from semantic_lifting.selections import (
    Illegal,
    Scores,
    Selections,
    adjustments,
    purchase,
)


def test_domains():
    s = Selections({"a": ["Y"], "b": ["Y"]})
    assert s.one("a", "rule", "XY") == "Y"
    with pytest.raises(Illegal):
        s.pick("b", "other", "XY", exclude=s.values["a"])
    for bad in ({}, {"a": "Y"}, {"a": ["X", "X"]}, {"a": [True, "X"]}):
        with pytest.raises(Illegal):
            Selections(bad).pick("a", "rule", "XY", 2)
    with pytest.raises(Illegal):
        Selections({"unearned": []}).finish()
    assert Selections({}, witness=True).pick("a", "rule", "XYZ", 2, exclude=("X",)) == (
        "Y",
        "Z",
    )


def test_budget():
    assert purchase({"A": 3}, 6, {"A": 2}) == 0
    for invalid in ({"A": 3}, {"A": True}, {"A": -1}, {"B": 1}):
        with pytest.raises(Illegal):
            purchase({"A": 3}, 6, invalid)


def test_independent_configuration():
    model = Scores((5, 3), {1: 0, 2: 1, 3: 2}, 3, 2, 4, 3, 8)
    model.check("array", [3, 5])
    model.check("budget", [1, 2])
    model.check("roll", [5, 8], [[4, 4, 1], [3, 2, 1]])
    assert adjustments("ABC", "AC", [[0, 1]]) == ((0, 0, 1), (1, 0, 0))
    assert model.apply([3, 5], [0, 1]) == (3, 6)
    for mode, values in [
        ("budget", [3, 3]),
        ("array", [3, 3]),
        ("roll", [2, 9]),
        ("roll", [True, 3]),
    ]:
        with pytest.raises(Illegal):
            model.check(mode, values)
    with pytest.raises(Illegal):
        model.check("roll", [5, 8], [[4, 4, 1], [3, 2, 0]])
    with pytest.raises(Illegal):
        model.apply([3, 8], [0, 1])
