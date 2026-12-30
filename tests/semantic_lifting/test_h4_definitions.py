"""Public controls for the offline SRD audit, including missing and competing evidence."""

import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice
from evals.semantic_lifting.srd_effects.composition.foundations.definitions import (
    projection as p,
    source as s,
    qualify as q,
)


def test_block_needs_independent_field_in_same_column():
    blocks = [s.Title(301, 55, 110, "Example")]
    ac = (301, 55, 180, "Optima-Bold", 9, "AC")
    s.check_blocks(blocks, [ac])
    for bad in ([], [ac, ac], [(301, 320, *ac[2:])]):
        with pytest.raises(Review):
            s.check_blocks(blocks, bad)


def test_titles_preserve_continuations_and_split_fonts():
    face = "GillSans-SemiBold"
    sc = face + "-SC700"
    lines = [
        (1, 45, 80, face, 14.8, "Surface"),
        (1, 100, 80, face, 14.8, "Rule"),
        (1, 314, 80, face, 12, "Other"),
        (1, 314, 91, face, 12, "Column"),
        (2, 45, 80, sc, 12, "A"),
        (2, 56, 83, sc, 8.4, "bc"),
        (2, 74, 80, sc, 12, "D"),
    ]
    assert [h.label for _, h in s.titles(lines)] == [
        "Surface Rule",
        "Other Column",
        "Abc D",
    ]


def test_conflict_cannot_be_resolved_by_order_or_reused():
    h = s.Title(230, 41, 59, "Device")
    candidates = {("magic item", h): ["table", "root"]}
    assert set(p.resolve(candidates, dict(anchors={"Device": "root"}))) == {"root"}
    for mapping in ({}, {"Device": "other"}, {"Device": "root", "Missing": "x"}):
        with pytest.raises(Review):
            p.resolve(candidates, dict(anchors=mapping))
    with pytest.raises(Review):
        p.resolve({("gear", h): ["r"], ("tool", h): ["r"]}, dict(anchors={}))


def test_evidence_is_distinct_from_entitlement():
    rows = [dict(id="option", kind="ability evidence", owner="x|y")]
    review = dict(parents={}, standalone=[])
    roots = {k: ("class", s.Title(1, 3, 5, k)) for k in ("x", "y")}
    with pytest.raises(Review):
        p.ownership(rows, roots, review)
    review["parents"] = {"x": ["option"]}
    owners = p.ownership(rows, roots, review)
    g = Slice({k: {} for k in ("x", "y", "option")}, [], {})
    cites = {k: {"e"} for k in g.nodes}
    p.enrich(g, roots, owners, {}, cites, "source")
    assert {e["predicate"] for e in g.edges} == {"evidence_for"}
    assert p.measure(g)[1] == {"option": ("x", "review")}
    g.edges.append(g.edges[0])
    with pytest.raises(Review):
        p.measure(g)
    review["parents"]["y"] = ["option"]
    with pytest.raises(Review):
        p.ownership(rows, roots, review)


def test_no_prefix_assumptions_or_incidental_reference():
    edges = [
        dict(subject=k, predicate="uses_concept", object=v)
        for k, v in [
            ("other", "monster"),
            ("other", "monster_stat_block_overview"),
            ("monster_1", "monster"),
        ]
    ]
    nodes = {k: dict(type="Rule", claim="Test: AC") for k in ["other", "monster_1"]}
    labels = {"monster": [s.Title(1, 1, 1, "Test")]}
    matches, _ = q.compare(Slice(nodes, edges, {}), [], labels, {})
    assert list(matches.values()) == [["other"]]
    with pytest.raises(Review):
        q.compare(Slice(nodes, edges, {}), [], {}, {})


def test_wrong_progression_rejected():
    g = Slice(
        {
            "test_progression": dict(
                columns=["Level", "Proficiency Bonus", "Class Features"],
                rows=[["1", "+2", "One, Two"]],
            )
        },
        [],
        {},
    )
    for row in (
        ("2", "+2", "One, Two"),
        ("1", "+3", "One, Two"),
        ("1", "+2", "One Two"),
    ):
        with pytest.raises(Review):
            q.compare(g, [], {}, {"Test": [row]})
