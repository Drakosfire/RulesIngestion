import pytest

from mechanical_definitions.class_grants import permissions
from semantic_lifting.srd_program import Slice, Review


def sample():
    row = {"name": "Example", "action": "opaque", "grants": []}
    graph = Slice(
        {
            "opaque": {
                "kind": "Spell",
                "name": "Example",
                "school": "X",
                "classes": ["actor"],
                "level": 2,
            },
            "table": {"list_tier": 2, "rows": [["Example", "X", "-"]]},
            "actor": {},
            "rule": {},
            "stat": {},
        },
        [],
        {"unit": {}},
    )
    for a, p, b in [
        ("opaque", "uses_concept", "actor"),
        ("table", "class_list_for", "actor"),
        ("actor", "casting_ability_rule", "rule"),
        ("rule", "casting_ability", "stat"),
        ("rule", "uses_concept", "stat"),
        *((k, "supported_by", "unit") for k in graph.nodes),
    ]:
        graph.edges.append(dict(subject=a, predicate=p, object=b))
    graph.edges.append(
        dict(
            subject="opaque",
            predicate="uses_concept",
            object="table",
            role="listed_in_not_prepared",
        )
    )
    return graph, row


def test_class_source_requires_both_list_and_ability():
    graph, row = sample()
    (grant,) = permissions(graph, row)
    assert grant == dict(
        caster="actor",
        source="Actor",
        ability="Stat",
        level=2,
        list="table",
        provider="rule",
    )
    row["grants"].append(grant)
    assert not list(permissions(graph, row))
    row["grants"].append(grant)
    with pytest.raises(Review, match="grant drift"):
        list(permissions(graph, row))


def test_incidental_link_never_grants_access():
    graph, row = sample()
    graph.edges[-1]["role"] = "mentioned"
    assert not list(permissions(graph, row))


@pytest.mark.parametrize(
    "defect",
    ["tier", "duplicate", "class", "ability", "evidence", "conflict", "school"],
)
def test_reject_inconsistent_source(defect):
    graph, row = sample()
    table = graph.nodes["table"]
    if defect == "tier":
        table["list_tier"] = 1
    if defect == "duplicate":
        table["rows"] *= 2
    if defect == "class":
        graph.nodes["opaque"]["classes"] = []
    if defect == "ability":
        graph.edges = [e for e in graph.edges if e["predicate"] != "casting_ability"]
    if defect == "evidence":
        graph.evidence.clear()
    if defect == "conflict":
        graph.edges.append(
            dict(subject="rule", predicate="casting_ability", object="other")
        )
    if defect == "school":
        table["rows"][0][1] = "Y"
    with pytest.raises(Review):
        list(permissions(graph, row))
