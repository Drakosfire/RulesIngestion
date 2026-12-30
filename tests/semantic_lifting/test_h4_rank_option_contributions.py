"""An independent configuration for list growth and conditional checks."""

from copy import deepcopy
import pytest
from semantic_lifting.rank_option_contributions import benefits
from semantic_lifting.reviewed import Review

SKILLS = {
    "charts": {"label": "Map Reading", "axis": "reason"},
    "repair": {"label": "Repair", "axis": "focus"},
}
TRACKS = {
    "selection": {
        "sources": {
            "pilot": {"cantrips": "Routes", "options": {"a": 0, "b": 0, "c": 0, "d": 1}}
        }
    },
    "tracks": {"pilot": {"rows": [{"Routes": "1"}, {"Routes": "2"}]}},
    "training": {"axes": ["reason", "focus"]},
}
CHECK = dict(
    ability="Reason",
    bonus_modifier="focus_modifier",
    skills=["Map Reading"],
    minimum_bonus=2,
)
GROWTH = dict(extra_pilot_cantrips=1)


def resolve(m, links=None, ranks=TRACKS):
    return benefits(
        m, "pilot", {"pilot", "charts"} if links is None else links, ranks, SKILLS
    )


def test_independent_benefits_compose():
    check = resolve(CHECK)
    grant = resolve(GROWTH)
    assert check == {
        "check": {
            "axis": "reason",
            "modifier": "focus",
            "minimum": 2,
            "skills": ["charts"],
        }
    }
    assert grant == {"allowance": {"column": "Routes", "amount": 1}}
    assert resolve({**CHECK, **GROWTH}) == {**check, **grant}
    assert resolve({"unrelated": True}) == {}


@pytest.mark.parametrize(
    "change",
    [
        {"extra_pilot_cantrips": True},
        {"extra_pilot_cantrips": 2},
        {"extra_foreign_cantrips": 1},
        {"ability": "Other"},
        {"skills": []},
        {"skills": ["Map Reading"] * 2},
        {"skills": ["Repair"]},
        {"bonus_modifier": "unknown_modifier"},
        {"minimum_bonus": True},
        {"minimum_bonus": None},
        {"when": "unknown"},
    ],
)
def test_refuse_invalid_or_incomplete_terms(change):
    with pytest.raises(Review):
        resolve({**CHECK, **GROWTH, **change})


def test_corroboration_and_each_rank_are_required():
    for links in [{"pilot"}, {"charts"}, {"pilot", "charts", "repair"}]:
        with pytest.raises(Review):
            resolve({**CHECK, **GROWTH}, links)
    ranks = deepcopy(TRACKS)
    ranks["tracks"]["pilot"]["rows"][1].clear()
    with pytest.raises(Review):
        resolve(GROWTH, ranks=ranks)
