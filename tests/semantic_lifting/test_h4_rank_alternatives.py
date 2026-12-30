import pytest
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review
from semantic_lifting.rank_alternatives import rules


def example():
    decisions = {
        "route": {"pick_count": 2, "options": ["north", "east", "sea"]},
        "north": {},
        "east": {},
        "sea": {},
        "ship": {"requires_choice": "sea"},
    }
    entries = {
        "out": dict(owner="guild", rank=2, refs=list(decisions)[:-1]),
        "later": dict(owner="guild", rank=8, refs=["ship"]),
    }
    nodes = {}
    edges = []
    for key, m in decisions.items():
        pos = "later" if key == "ship" else "out"
        rank = entries[pos]["rank"]
        nodes[key] = dict(id=key, type="Rule", mechanics=m, class_level=rank)
        edges.extend(
            [
                dict(
                    subject=key,
                    predicate="feature_evidence_for",
                    object="guild",
                    rank=rank,
                    anchor=pos,
                ),
                dict(subject=key, predicate="supported_by", object=key),
            ]
        )
        if key not in ("ship", "route"):
            edges.append(dict(subject=key, predicate="uses_concept", object="route"))
    return (
        Slice(nodes, edges, dict.fromkeys(nodes, {})),
        {k: k.title() + ". Text" for k in nodes},
        dict(branches={"crew": dict(definitions=entries)}),
    )


def test_other_domain_and_local_cap():
    g, u, p = example()
    group = rules(g, u, p)["route"]
    assert (
        group["track"] == "crew" and group["owner"] == "guild" and group["count"] == 2
    )
    assert group["options"] == dict(north="North", east="East", sea="Sea")
    assert group["consequences"] == {"ship": dict(option="sea", anchor="later", rank=8)}


@pytest.mark.parametrize(
    "fault",
    [
        {"pick_count": False},
        {"pick_count": 3},
        {"pick_count": 0},
        {"options": ["north", "north", "sea"]},
        {"options": ["north", "ship", "sea"]},
        {"options": ["north", "absent", "sea"]},
        {"when": "unknown"},
        {"older_subclass_duplicate_policy": "stack"},
    ],
)
def test_reject_invalid_options(fault):
    g, u, p = example()
    g.nodes["route"]["mechanics"].update(fault)
    with pytest.raises(Review):
        rules(g, u, p)


@pytest.mark.parametrize("wrong", ["route", "ship", "absent", 2])
def test_unknown_dependencies(wrong):
    g, u, p = example()
    g.nodes["ship"]["mechanics"]["requires_choice"] = wrong
    with pytest.raises(Review):
        rules(g, u, p)


def test_duplicate_heading():
    g, u, p = example()
    u["sea"] = u["east"]
    with pytest.raises(Review):
        rules(g, u, p)
