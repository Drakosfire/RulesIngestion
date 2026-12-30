import pytest
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review
from semantic_lifting.rank_fixed import fixed_links, verify


def fixture():
    nodes = {
        "alpha": {},
        "beta": {},
        "table": {
            "type": "Rule",
            "class_level": 2,
            "columns": ["Alpha Level", "Spells"],
            "rows": [["2", "A"], ["4", "B"]],
            "mechanics": {"level_basis": "alpha_level", "grant": "always_prepared"},
        },
        "rule": {
            "mechanics": {"counts_against_prepared_limit": False, "counts_as": "alpha"}
        },
        "one": {},
        "two": {},
    }
    edges = [
        dict(
            subject="table",
            predicate="feature_evidence_for",
            object="beta",
            anchor="mark",
            rank=2,
        ),
        dict(subject="beta", predicate="subclass_of", object="alpha"),
        dict(subject="rule", predicate="uses_concept", object="alpha"),
    ]
    edges.extend(
        dict(subject="table", predicate="uses_concept", object=t)
        for t in ("one", "two", "rule")
    )
    edges.extend(
        dict(subject=k, predicate="supported_by", object="page") for k in nodes
    )
    g = Slice(nodes, edges, {"page": {}})
    port = {
        "selection": {"sources": {"alpha": {}}, "labels": {"one": "A", "two": "B"}},
        "tracks": {"alpha": {"rows": [{}] * 4}},
        "branches": {
            "alpha": {
                "definitions": {"mark": {"owner": "beta", "rank": 2, "refs": ["table"]}}
            }
        },
    }
    return g, port


def test_direct_and_staged_grants():
    g, port = fixture()
    expected = fixed_links(g, port)
    assert [(e["object"], e["rank"]) for e in expected] == [("one", 2), ("two", 4)]
    g.edges.extend(expected)
    verify(g, expected)
    g.nodes["table"] = {
        "type": "Rule",
        "class_level": 2,
        "mechanics": {"always_prepared": ["one", "two"]},
    }
    direct = fixed_links(g, port)
    assert [e["rank"] for e in direct] == [2, 2]
    with pytest.raises(Review):
        verify(g, direct)
    g.nodes["table"]["mechanics"]["while_active"] = True
    with pytest.raises(Review):
        fixed_links(g, port)


@pytest.mark.parametrize(
    "change",
    [
        {"rows": [["2", "B"], ["3", "B"]]},
        {"rows": [["2", "B"], ["5", "A"]]},
        {"rows": [["1", "A"], ["4", "B"]]},
        {"rows": [["2", "A"], ["4", "C"]]},
        {"class_level": 1},
        {"columns": ["Beta Level", "Spells"]},
        {"mechanics": {"grant": "always_prepared", "level_basis": "total"}},
        {
            "mechanics": {
                "grant": "always_prepared",
                "level_basis": "alpha_level",
                "counts_against_ordinary_preparation": True,
            }
        },
    ],
)
def test_rejects_incomplete_or_wrong_schedule(change):
    g, port = fixture()
    g.nodes["table"].update(change)
    with pytest.raises(Review):
        fixed_links(g, port)


@pytest.mark.parametrize(
    "change",
    [{"counts_as": "beta"}, {"counts_against_prepared_limit": 0}, {"usage_limit": 1}],
)
def test_exemption(change):
    g, port = fixture()
    g.nodes["rule"]["mechanics"].update(change)
    with pytest.raises(Review):
        fixed_links(g, port)
