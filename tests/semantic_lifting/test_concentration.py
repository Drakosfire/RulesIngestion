import pytest

from semantic_lifting.concentration import bindings, formula
from semantic_lifting.derive import Route
from semantic_lifting.srd_program import Review, Slice


def test_formula_is_data():
    data = {
        "basis": "damage_taken_before_hp_allocation",
        "divisor": 3,
        "minimum_dc": 5,
        "maximum_dc": 42,
    }
    assert formula(data) == {"divisor": 3, "minimum": 5, "maximum": 42}
    for bad in (
        {"basis": "hp_lost"},
        {"divisor": 0},
        {"minimum_dc": 43},
        {"maximum_dc": True},
    ):
        with pytest.raises(Review):
            formula({**data, **bad})


def test_boundary_roles_not_spell_identity():
    g = Slice(
        {
            "a": {"damage_boundary": "alpha", "any_of": ["alpha"]},
            "b": {"damage_boundary": "beta"},
        },
        [{"subject": k, "predicate": "supported_by", "object": "unit"} for k in "ab"],
        {"unit": {}},
    )
    r = Route(g, {})
    stops = {"alpha": "a"}
    stages = {"b": {"boundaries": [{"event": "beta", "owner": "recipient"}]}}
    assert bindings(r, {"stops": stops, "stages": {}}) == {
        "kind": "stop",
        "event": "alpha",
    }
    assert bindings(r, {"stops": {}, "stages": stages}) == {
        "kind": "repeat",
        "event": "beta",
    }
    with pytest.raises(Review):
        bindings(r, {"stops": stops, "stages": stages})
    stages["b"]["boundaries"][0]["owner"] = "caster"
    with pytest.raises(Review):
        bindings(r, {"stops": {}, "stages": stages})
