from copy import deepcopy
import pytest
from semantic_lifting.srd_program import Slice, Review
from evals.semantic_lifting.srd_effects.composition.clouds.graph import attach


def sample():
    nodes = {
        "a": {},
        "m": dict(
            semantics={},
            mechanics=dict(
                event="caster_turn_start", direction="away_from_caster", feet=15
            ),
        ),
        "d": dict(
            semantics={},
            mechanics=dict(events=["area_enters_space"], moving_cloud=True),
        ),
        "spell_range_movable": {},
    }
    links = [dict(subject="a", predicate="uses_concept", object=o) for o in ("m", "d")]
    links.extend(dict(subject=k, predicate="supported_by", object="e") for k in nodes)
    return Slice(nodes, links, {"e": {}})


def test_motion_qualification():
    g = sample()
    for broken in ("links", "evidence", "unknown", "crossing"):
        bad = deepcopy(g)
        if broken == "links":
            bad.edges.pop(0)
        if broken == "evidence":
            bad.evidence.clear()
        if broken == "unknown":
            bad.nodes["m"]["mechanics"]["extra"] = True
        if broken == "crossing":
            bad.nodes["d"]["mechanics"]["events"] = ["enters"]
        with pytest.raises(Review):
            attach(bad, "a", "m", "d")
    attach(g, "a", "m", "d")
    assert g.concept("a", "motion_provider") == g.concept("d", "crossing_source") == "m"
    assert g.concept("m", "range_policy") == "spell_range_movable"
    assert g.nodes["m"]["mechanics"]["feet"] == 15
    assert g.nodes["m"]["mechanics"]["choice"] is False
