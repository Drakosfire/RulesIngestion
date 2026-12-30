"""Boundary joins must not grant benefits or collapse repeated occurrences."""

import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice
from evals.semantic_lifting.srd_effects.composition.foundations.class_features import (
    boundaries as b,
    features as f,
)


def heading(rank, title, owner="artisan"):
    return dict(rank=rank, title=title, job="artisan", owner=owner, page=35)


def cases():
    heads = dict(
        a=heading(1, "Craft"),
        b=heading(2, "Artisan Subclass"),
        c=heading(2, "Aim", "smith"),
        d=heading(2, "Forge", "smith"),
        e=heading(4, "Craft"),
        f=heading(5, "Stoke", "smith"),
    )
    slots = [
        "Craft",
        "Artisan Subclass",
        "Craft (two uses)",
        "Craft",
        "Subclass feature",
        None,
    ]
    return heads, {i: {"Class Features": s} for i, s in enumerate(slots, 1)}


def test_occurrence_is_not_a_grant():
    heads, rows = cases()
    result = b.occurrences("artisan", "smith", heads, rows)
    assert [x["anchors"] for x in result] == [
        ["a"],
        ["b", "c", "d"],
        ["a"],
        ["e"],
        ["f"],
    ]
    assert [x["mode"] for x in result] == [
        "first",
        "first",
        "repeat",
        "first",
        "branch",
    ]
    assert result[2]["label"] == "Craft (two uses)"
    assert all("grant" not in x for x in result)


@pytest.mark.parametrize("fault", ["future", "lost", "foreign", "duplicate", "missing"])
def test_no_silent_coercion(fault):
    heads, rows = cases()
    if fault == "future":
        heads["a"]["rank"] = 2
    if fault == "lost":
        rows[4]["Class Features"] = None
    if fault == "foreign":
        heads["d"]["owner"] = "tailor"
    if fault == "duplicate":
        heads["e"]["rank"] = 1
    if fault == "missing":
        del heads["f"]
    with pytest.raises(Review):
        b.occurrences("artisan", "smith", heads, rows)


def test_baseline_offset_does_not_reorder_a_spell():
    spans = [
        (35, 63, 30, "GillSans-SemiBold", 12, "Level 3: Aim"),
        (35, 63, 47, "Cambria", 10, "Use"),
        (35, 91, 44, "Cambria-Italic", 10, "Lens"),
        (35, 112, 47, "Cambria", 10, "now."),
        (35, 63, 59, "Cambria", 10, "Once."),
    ]
    assert f.passages(spans, {"a": dict(point=f.pos(35, 63, 30))}) == {
        "a": "level3aimuselensnowonce"
    }


def test_rank_conflict_and_stale_review_refused():
    g = Slice(
        {"record": dict(type="Rule", class_level=1)},
        [dict(subject="record", predicate="supported_by", object="ref")],
        {"ref": dict(pdf_page=35)},
    )
    index = {"record": dict(definition_owner="artisan")}
    heads = {"a": heading(1, "Craft")}
    found = {"record": {"a": 1}}
    with pytest.raises(Review):
        b.attach(g, heads, found, index, {"a": ["record"]}, "edition")
    with pytest.raises(Review):
        b.attach(
            g, heads, found, {"record": dict(definition_owner="smith")}, {}, "edition"
        )
    with pytest.raises(Review):
        b.attach(g, {"a": heading(3, "Craft")}, found, index, {}, "edition")
    b.attach(g, heads, found, index, {}, "edition")
    assert g.links("record", "feature_evidence_for") == {"artisan"}
    assert not g.links("record", "grants")
