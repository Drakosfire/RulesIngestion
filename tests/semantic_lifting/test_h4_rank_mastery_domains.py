"""Cross the independent axes using a non-fantasy configuration."""

import pytest
from semantic_lifting.rank_mastery_domains import limits
from semantic_lifting.reviewed import Review

TRACK = {"table": "nav", "rows": [{"Charts": "1"}, {"Charts": "2"}]}
ITEMS = {
    k: {"category": "map", "traits": t}
    for k, t in [("bay", ["water"]), ("sea", ["water"]), ("peak", ["land"])]
}
TERMS = {"event": "landfall", "change_page": 3}


@pytest.mark.parametrize("dynamic", [True, False])
@pytest.mark.parametrize("gated", [True, False])
@pytest.mark.parametrize("bounded", [True, False])
def test_independent_requirements(dynamic, gated, bounded):
    policy = dict(
        TERMS,
        traits=["water"],
        **({"column": "Charts"} if dynamic else {"count": "slots"}),
    )
    if bounded:
        policy["maximum"] = 1
    terms = dict(slots=2, requires_proficiency=gated)
    domain, flag, capacity, changes = limits("captain", TRACK, policy, terms, ITEMS)
    assert domain == {"bay", "sea"} and flag is gated
    assert capacity == ([1, 2] if dynamic else [2, 2])
    assert changes == ([1, 1] if bounded else capacity)


@pytest.mark.parametrize(
    "override",
    [
        {"traits": ["steam"]},
        {"column": "Charts"},
        {"maximum": 0},
        {"event": "night"},
        {"maximum": 3},
        {"extra": []},
    ],
)
def test_incomplete_or_conflicting_terms(override):
    policy = {**TERMS, "count": "slots", **override}
    with pytest.raises(Review):
        limits(
            "scout",
            TRACK,
            policy,
            dict(slots=2, replace_event="finish_landfall"),
            ITEMS,
        )
