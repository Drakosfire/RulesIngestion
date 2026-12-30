import json
from pathlib import Path
import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice
from semantic_lifting.rank_eligibility import relationship


def case():
    g = Slice({}, [], {"p": {}})
    for k, level in [("boost", 1), ("eject", 3), ("divert", 2)]:
        g.nodes[k] = dict(class_level=level, mechanics=dict(action="instant"))
        g.edges.extend(
            [
                dict(
                    subject=k,
                    object="pilot",
                    rank=level,
                    predicate="feature_evidence_for",
                ),
                dict(subject=k, object="pilot", predicate="evidence_for"),
                dict(subject=k, object="p", predicate="supported_by"),
            ]
        )
    g.nodes["eject"]["mechanics"].update(trigger="boost_now")
    g.nodes["divert"]["mechanics"] = dict(trigger="stall", resource="fuel")
    g.edges.append(dict(subject="divert", object="fuel", predicate="uses_concept"))
    return g


@pytest.mark.parametrize(
    "who,kind", [("divert", "alternative"), ("eject", "activation")]
)
def test_independent(who, kind):
    g = case()
    data = dict(subject=who, object="boost", predicate="uses_concept", role="control")
    assert relationship(g, data, kind, "fuel")["relation"] == kind
    with pytest.raises(Review):
        relationship(
            g, data, "activation" if kind == "alternative" else "alternative", "fuel"
        )
    g.nodes[who]["class_level"] += 1
    with pytest.raises(Review):
        relationship(g, data, kind, "fuel")


def test_results():
    result = json.loads(
        Path(
            "evals/semantic_lifting/srd_effects/composition/foundations/rank_eligibility/summary.json"
        ).read_bytes()
    )
    assert result["windows"] == {
        "fighter_second_wind": {
            "pool": "fighter_second_wind_uses",
            "track": "fighter",
            "start": 1,
            "before": 5,
        },
        "orc_adrenaline_rush": {"origin": "Orc", "pool": "orc_adrenaline_rush"},
    }
    assert result["stats"]["rejected"] == 14
    assert len(result["holds"]) == 6
