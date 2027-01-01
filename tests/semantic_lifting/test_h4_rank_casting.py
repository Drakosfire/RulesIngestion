"""Unaffiliated configuration and damaged typed links without a private book."""

import pytest
from semantic_lifting.rank_casting import derive
from semantic_lifting.reviewed import Review, Slice


def fixture():
    nodes = {
        "navigation": {},
        "sighting": {
            "mechanics": {
                "adds": ["spellcasting_ability_modifier", "proficiency_bonus"]
            }
        },
        "guide": {
            "mechanics": {
                "adds": ["spellcasting_ability_modifier", "proficiency_bonus"],
                "base": 2,
            }
        },
        "obstacle": {
            "mechanics": {
                "adds": ["spellcasting_ability_modifier", "proficiency_bonus"],
                "base": 11,
            }
        },
        "source": {"subject": "grant_instance"},
        "joint": {"mechanics": {"ability_basis": "source_class"}},
        "schedule": {},
        "shared": {
            "mechanics": {"level_basis": "total_character_level", "table": "schedule"}
        },
        "scale": {},
        "pilot": {},
        "licence": {},
        "distance": {},
        "focus": {},
    }
    edges = []

    def link(s, p, o, role=None):
        edges.append(dict(subject=s, predicate=p, object=o, role=role))

    link("navigation", "uses_concept", "sighting", "spell_bonus")
    link("navigation", "uses_concept", "guide", "sheet_bonus")
    link("guide", "uses_concept", "source", "ability_source_context")
    link("source", "uses_concept", "obstacle", "context")
    link("obstacle", "uses_concept", "source", "ability_source_context")
    link("obstacle", "ability_policy", "source")
    link("joint", "uses_concept", "source", "context")
    link("schedule", "rank_basis", "shared", "bonus")
    for s in ("sighting", "obstacle"):
        link(s, "uses_concept", "shared", "proficiency_based_on_total_character_level")
    link("obstacle", "spellcasting_ability_modifier", "scale")
    link("schedule", "growth_basis", "scale", "modifier")
    link("pilot", "casting_ability_rule", "licence")
    link("licence", "casting_ability", "focus")
    link("licence", "feature_evidence_for", "pilot")
    edges[-1]["rank"] = 1
    link("pilot", "uses_progression", "distance")
    link("licence", "uses_concept", "focus")
    return Slice(nodes, edges, {}), dict(
        training=dict(axes=["focus", "speed"]),
        tracks={"pilot": dict(table="distance")},
        selection={"sources": {"pilot": {}}},
    )


def test_separate_offsets_reuse_one_owner_and_aggregate():
    graph, ranks = fixture()
    result, _ = derive(graph, ranks)
    assert result == dict(
        inputs={"pilot": "focus"}, bases=dict(attack=2, difficulty=11)
    )


@pytest.mark.parametrize(
    "fault",
    ["owner", "total", "axis", "duplicate", "scale", "extra", "boolean", "counter"],
)
def test_incomplete_or_ambiguous_binding(fault):
    g, ranks = fixture()
    if fault == "owner":
        g.edges[-3]["object"] = "foreign"
    elif fault == "total":
        g.edges[8]["object"] = "initial"
    elif fault == "axis":
        g.edges[-1]["object"] = "speed"
    elif fault == "duplicate":
        g.edges.append(dict(g.edges[-4]))
    elif fault == "scale":
        g.edges[10]["object"] = "wrong"
    elif fault == "extra":
        g.nodes["guide"]["mechanics"]["adjust"] = 1
    elif fault == "boolean":
        g.nodes["obstacle"]["mechanics"]["base"] = True
    else:
        ranks["selection"]["sources"]["other"] = {}
    with pytest.raises(Review):
        derive(g, ranks)
