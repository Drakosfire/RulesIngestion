"""No private book, graph, worker or deployment required."""

import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice
from evals.semantic_lifting.srd_effects.composition.foundations.components import (
    components as c,
)

blocks = {"root": dict(page=1, x=61, y=20, title="Marsh Stalker")}
spans = [
    (1, 61, 32, "Optima-Bold", 9, "AC"),
    (1, 61, 50, "GillSans", 12, "Actions"),
    (1, 61, 69, "Optima-BoldItalic", 9.5, "Sting (Recharge"),
    (1, 139, 69, "Optima-BoldItalic", 9.5, "5–6)."),
]
review = dict(anchors={}, shared={}, corrected={})


def edge(k, p, v, **kw):
    return dict(subject=k, predicate=p, object=v, **kw)


def sample():
    return Slice(
        dict(
            root=dict(type="Rule"),
            sting=dict(type="Rule", claim="Sting: melee"),
            pool=dict(type="Rule"),
        ),
        [
            edge("sting", "uses_concept", "root"),
            edge("sting", "supported_by", "pdf:edition:1:ref"),
        ],
        {},
    )


def test_split_column_order_and_reset():
    assert c.labels(reversed(spans), blocks)[0]["title"] == "Sting (Recharge 5–6)."
    wrapped = spans[:-1] + [(1, 61, 81, "Optima-BoldItalic", 9.5, "5–6).")]
    assert c.labels(wrapped, blocks) == c.labels(spans, blocks)
    rest = [
        (1, 313, 35, "Optima-Bold", 9, "AC"),
        (1, 313, 60, "Optima-BoldItalic", 9.5, "Bite."),
    ]
    with pytest.raises(Review, match="unowned"):
        c.labels(spans + rest, {**blocks, "other": dict(page=1, x=313, y=20)})
    for bad in (spans[1:], spans[:-1], spans + [spans[0]]):
        with pytest.raises(Review):
            c.labels(bad, blocks)


def test_role_reference_and_foreign_citation_are_not_ownership():
    printed = c.labels(spans, blocks)
    for change in ["foreign", "reference", "competing", "page"]:
        g = sample()
        if change == "foreign":
            g.edges[1]["object"] = "pdf:other:1:ref"
        if change == "page":
            g.edges[1]["object"] = "pdf:edition:2:ref"
        if change == "reference":
            g.edges[0]["role"] = "summoned_creature_stat_block"
        if change == "competing":
            g.nodes["pool"]["claim"] = "Sting."
            g.edges.extend(
                [
                    edge("root", "has_rule", "pool"),
                    edge("pool", "supported_by", "pdf:edition:1:ref"),
                ]
            )
        with pytest.raises(Review):
            c.align(g, printed, blocks, "edition", review)


def test_indirect_component_and_owner_correction():
    g = sample()
    g.edges[0] = edge("sting", "uses_concept", "pool", role="legendary_action_pool")
    g.edges.extend(
        [edge("pool", "uses_concept", "root"), edge("sting", "evidence_for", "other")]
    )
    grouped = c.align(g, c.labels(spans, blocks), blocks, "edition", review)
    from copy import deepcopy

    with pytest.raises(Review, match="ownership review"):
        c.apply(deepcopy(g), grouped, review)
    c.apply(g, grouped, dict(corrected={"sting": ["other", "root"]}))
    assert c.measure(g) == grouped
    assert g.links("sting", "evidence_for") == {"root"}
    assert g.edges[3]["previous_owner"] == "other"
    g.edges.append(g.edges[-1])
    with pytest.raises(Review):
        c.measure(g)


def test_bundle_needs_explicit_cardinality():
    g = sample()
    printed = c.labels(
        spans + [(1, 61, 95, "Optima-BoldItalic", 9.5, "Retreat.")], blocks
    )
    decision = dict(anchors={"1@61,95": "sting"}, shared={})
    with pytest.raises(Review, match="bundle"):
        c.align(g, printed, blocks, "edition", decision)
    decision["shared"] = {"sting": 2}
    assert len(c.align(g, printed, blocks, "edition", decision)["sting"]) == 2
    with pytest.raises(Review, match="unused"):
        c.align(g, printed[:1], blocks, "edition", decision)
