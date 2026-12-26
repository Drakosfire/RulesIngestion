import pytest
from mechanical_definitions.origin_grants import sources
from semantic_lifting.srd_program import Slice, Review


def fixture():
    nodes = {
        "origin": {
            "mechanics": {"ability_choices": ["Wisdom", "Charisma"]},
            "columns": ["Path"],
            "rows": [["Blue"], ["Green"]],
            "choice_column": "Path",
            "cantrip_roles": {"Blue": "cold", "Green": "hot"},
            "sheet_source": "Origin",
        },
        "s": {},
        "wisdom": {},
        "charisma": {},
        "opaque": {"kind": "Spell", "level": 0},
        "other": {"kind": "Spell", "level": 0},
    }
    edges = [
        dict(subject="origin", predicate="uses_concept", object=key, role=role)
        for key, role in [("opaque", "hot"), ("other", "cold"), ("s", None)]
    ]
    edges.append(dict(subject="origin", predicate="granted_by_species", object="s"))
    edges.extend(
        dict(subject=k, predicate="supported_by", object="unit") for k in nodes
    )
    return Slice(nodes, edges, {"unit": {}})


def test_choice_identity_and_ability_options():
    g = fixture()
    grants = dict(sources(g, "origin"))
    assert grants["opaque"]["choice"] == "Green"
    assert grants["other"]["abilities"] == ["Wisdom", "Charisma"]


@pytest.mark.parametrize(
    "defect", ["paid", "duplicate", "ability", "evidence", "species"]
)
def test_hold(defect):
    g = fixture()
    if defect == "paid":
        g.nodes["opaque"]["level"] = 1
    if defect == "duplicate":
        g.nodes["origin"]["cantrip_roles"]["Green"] = "cold"
    if defect == "ability":
        g.nodes["origin"]["mechanics"]["ability_choices"] = []
    if defect == "evidence":
        g.evidence.clear()
    if defect == "species":
        g.edges[2]["object"] = "opaque"
    with pytest.raises(Review):
        list(sources(g, "origin"))
