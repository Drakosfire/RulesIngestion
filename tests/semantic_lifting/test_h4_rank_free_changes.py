import pytest
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review
from semantic_lifting.rank_free_changes import policies, relationship


def fixture():
    nodes = {
        "pool": {"list_tier": 0},
        "other": {"list_tier": 0},
        "rule": {
            "type": "Rule",
            "class_level": 1,
            "mechanics": {
                "event": "gain_alpha_level",
                "maximum_changes": 1,
                "source": "pool",
            },
        },
    }
    edges = [
        dict(subject=s, predicate=p, object=o)
        for s, p, o in [
            ("rule", "supported_by", "text"),
            ("pool", "supported_by", "page"),
            ("rule", "feature_evidence_for", "alpha"),
            ("pool", "class_list_for", "alpha"),
        ]
    ]
    g = Slice(nodes, edges, {"text": {}, "page": {}})
    port = {
        "selection": {"sources": {"alpha": {"cantrips": "Tokens"}}},
        "tracks": {"alpha": {"rows": [{"Tokens": "2"}, {"Tokens": "3"}]}},
    }
    return g, port


def test_choice_group_does_not_need_a_prepared_change_policy():
    g, port = fixture()
    g.nodes["rule"]["mechanics"].update(initial_count=2, extra_alpha_levels=[2])
    edge = relationship(g, port, "alpha", "rule")
    g.edges.append(edge)
    assert policies(g, port, {"alpha"}) == {
        "alpha": {"event": "advance", "limit": "one"}
    }
    g.nodes["pool"]["label"] = "changed"
    with pytest.raises(Review):
        policies(g, port, {"alpha"})


@pytest.mark.parametrize(
    "change",
    [
        {"maximum_changes": True},
        {"maximum_changes": 2},
        {"replace_event": "gain_alpha_level"},
        {"event": "gain_beta_level"},
        {"event": "finish_long_rest"},
        {"source": "other"},
        {"initial_count": 2, "extra_alpha_levels": [3]},
        {"initial_count": 1, "extra_alpha_levels": [2]},
        {"recommendations_required": True},
        {"special_exception": True},
    ],
)
def test_rejects_unsupported_condition(change):
    g, port = fixture()
    g.nodes["rule"]["mechanics"].update(change)
    with pytest.raises(Review):
        relationship(g, port, "alpha", "rule")


def test_rejects_conflicting_reference_and_missing_evidence():
    g, port = fixture()
    g.edges.append(dict(subject="rule", predicate="uses_concept", object="other"))
    with pytest.raises(Review):
        relationship(g, port, "alpha", "rule")
    g.edges.pop()
    g.evidence.clear()
    with pytest.raises(Review):
        relationship(g, port, "alpha", "rule")
