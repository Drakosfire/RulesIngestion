"""The same terms in a two-axis vehicle game."""

from copy import deepcopy

import pytest
from semantic_lifting.rank_advances import terms, verify_edges
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def fixture():
    axes = dict(r="Range", s="Speed")
    nodes = dict(
        drive={},
        classA={},
        classB={},
        bonus=dict(mechanics=dict(allowed=["Speed"], increase=2, max=10)),
        tune=dict(
            class_level=3, mechanics=dict(scores=["Range", "Speed"], cap=12, increase=3)
        ),
    )
    edges = [dict(subject=k, predicate="supported_by", object="proof") for k in nodes]
    edges.extend(
        [
            dict(subject=k, predicate="uses_concept", object="bonus")
            for k in ("classA", "classB")
        ]
    )
    edges.extend(
        [
            dict(subject="bonus", predicate="uses_concept", object="drive"),
            dict(subject="tune", predicate="feature_evidence_for", object="crew"),
        ]
    )
    policy = dict(
        root="drive",
        elective={"bonus": "in"},
        supplement={},
        automatic=["tune"],
        unchanged=[],
    )
    tracks = dict(
        crew=dict(
            definitions=dict(
                post=dict(rank=3, title="Tune", owner="crew", refs=["tune"])
            ),
            entries=[dict(rank=3, anchors=["post"])],
        )
    )
    return (
        Slice(nodes, edges, dict(proof={})),
        policy,
        axes,
        tracks,
        dict(classA={}, classB={}),
    )


def test_same_definition_two_owners_and_an_automatic_increase():
    g, *rest = fixture()
    links, port, _ = terms(g, *rest)
    assert port["selected"] == dict(classA="bonus", classB="bonus")
    assert port["rules"]["tune"] == dict(cap=12, allowed=["r", "s"], patterns=[[3, 3]])
    assert port["rules"]["bonus"] == dict(cap=10, allowed=["s"], patterns=[[2]])
    g.edges += deepcopy(links)
    verify_edges(g, links)
    g.edges[-1]["terms"]["cap"] += 1
    with pytest.raises(Review):
        verify_edges(g, links)


@pytest.mark.parametrize(
    "case", ["role", "citation", "axis", "cap", "ambiguous", "schedule", "double"]
)
def test_reject_unknown_or_ambiguous_terms(case):
    g, policy, axes, tracks, options = fixture()
    if case == "role":
        g.edges[-3]["role"] = "comparison"
    elif case == "citation":
        g.edges.pop(0)
    elif case == "axis":
        g.nodes["tune"]["mechanics"]["scores"] = ["Speed", "Speed"]
    elif case == "cap":
        g.nodes["bonus"]["mechanics"]["max"] = True
    elif case == "ambiguous":
        g.nodes["bonus"]["mechanics"]["cap"] = 10
    elif case == "schedule":
        tracks["crew"]["entries"][0]["rank"] = 2
    elif case == "double":
        policy["supplement"]["tune"] = {}
    with pytest.raises(Review):
        terms(g, policy, axes, tracks, options)
