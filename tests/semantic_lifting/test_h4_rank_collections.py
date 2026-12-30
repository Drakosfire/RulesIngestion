import pytest
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review
from semantic_lifting.rank_collections import schedules, verify


def fixture():
    nodes = {
        "amber": {},
        "branch": {},
        "inventory": {},
        "tier": {"list_tier": 1},
        "start": {
            "id": "start",
            "op": "distinct_subset",
            "pool": "level_one_amber_spells",
            "selection_input": "book",
            "scope": {"event": "initial_spellbook", "amber_level": 1},
            "type": "Rule",
            "count": 2,
        },
        "advance": {
            "mechanics": {
                "first_advance_amber_level": 2,
                "minimum_spellbook_spell_level": 1,
                "requires_amber_spell": True,
                "slot_level_source": "table",
                "spells_per_amber_level": 1,
            }
        },
        "prepare": {
            "mechanics": {
                "requires_book_membership": True,
                "slot_level_source": "table",
                "preparation_count_source": "table",
            }
        },
        "pick": {
            "op": "distinct_subset",
            "selection_input": "prepared",
            "slot_level_limit": 1,
            "count": 1,
            "pool": "character_spellbook",
        },
        "special": {
            "mechanics": {
                "initial_count": 1,
                "initial_max_spell_level": 2,
                "later_count": 1,
                "later_requires_eligible_slot_level": True,
                "later_trigger": "new_amber_class_slot_level",
                "school": "Sea",
                "amber_spell_required": True,
            }
        },
        "a": {"school": "Lake"},
        "b": {"school": "Sea"},
        "c": {"school": "Sea"},
        "table": {},
    }
    edges = []

    def link(source, pred, *ids):
        edges.extend(dict(subject=source, predicate=pred, object=key) for key in ids)

    for key in nodes:
        link(key, "supported_by", "page")
    link("amber", "has_rule", "advance", "prepare")
    link("amber", "selection_limits", "prepare")
    link("advance", "uses_concept", "inventory", "amber", "table", "start")
    link("start", "uses_concept", "inventory")
    link("start", "selection_pool", "tier")
    link("tier", "class_list_for", "amber")
    link("prepare", "uses_concept", "inventory", "pick")
    link("pick", "selection_pool", "start")
    link("branch", "subclass_of", "amber")
    link("special", "uses_concept", "advance", "inventory")
    for key in ["start", "advance", "special"]:
        extra = key == "special"
        edges.append(
            dict(
                subject=key,
                predicate="feature_evidence_for",
                object="branch" if extra else "amber",
                rank=2 if extra else 1,
                anchor="extra" if extra else "base",
            )
        )
    port = {
        "selection": {
            "sources": {
                "amber": {
                    "prepared": "P",
                    "options": {"a": 1, "b": 1, "c": 2},
                    "requires_collection": True,
                }
            }
        },
        "tracks": {"amber": {"table": "table", "rows": [{"P": "1"}, {"P": "2"}]}},
        "branches": {
            "amber": {
                "definitions": {
                    "base": {"rank": 1, "owner": "amber", "refs": ["start", "advance"]},
                    "extra": {"rank": 2, "owner": "branch", "refs": ["special"]},
                }
            }
        },
    }
    return Slice(nodes, edges, {"page": {}}), port


def test_collection_thresholds_and_independent_source():
    g, p = fixture()
    base = schedules(g, p, False)
    expected = schedules(g, p)
    assert expected[:2] == base
    assert [e["count"] for e in expected] == [2, 1, 1, 1]
    assert expected[-1]["allowed"] == ["b", "c"]
    assert expected[-1]["optional"] and expected[-1]["simultaneous"] == "unresolved"
    g.edges.extend(expected)
    verify(g, schedules(g, p))
    g.nodes["c"]["school"] = "Lake"
    with pytest.raises(Review):
        verify(g, schedules(g, p))


@pytest.mark.parametrize(
    "key,change",
    [
        ("advance", {"spells_per_amber_level": True}),
        ("advance", {"slot_level_source": "other"}),
        ("advance", {"minimum_spellbook_spell_level": 0}),
        ("special", {"later_trigger": "new_total_slot_level"}),
        ("special", {"school": "unknown"}),
        ("special", {"only_on_first_rest": True}),
        ("prepare", {"requires_book_membership": False}),
    ],
)
def test_wrong_collection_semantics(key, change):
    g, p = fixture()
    g.nodes[key]["mechanics"].update(change)
    with pytest.raises(Review):
        schedules(g, p)


def test_invalid_initial_choice():
    g, p = fixture()
    g.nodes["start"]["count"] = 3
    with pytest.raises(Review):
        schedules(g, p)
