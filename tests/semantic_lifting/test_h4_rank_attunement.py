"""Attunement evidence can be checked without any licensed source files."""

from types import SimpleNamespace

import pytest
from semantic_lifting.reviewed import Review, Slice
from evals.semantic_lifting.srd_effects.composition.foundations.rank_attunement.reader import (
    align,
    requirement,
    subtitle,
)

H = SimpleNamespace(page=6, x=48, y=42, label="Mirror")
BASE = "Glass, Rare"
RULE = BASE + " (Requires Attunement by an Artist)"
UNIT = H.label + " — " + RULE


def link(owner, key, predicate="supported_by"):
    return dict(subject=owner, predicate=predicate, object=key)


def read(edges, units, *, page=6, heading=RULE, source="book"):
    anchor = dict(
        family="magic item", page=6, x=48, y=42, title="Mirror", source="book"
    )
    graph = Slice(
        {"item": dict(definition_witness=anchor)},
        edges,
        {ref: dict(pdf_page=page) for ref in units},
    )
    return align(graph, units, "item", H, source, [(48, 54, heading)], list(units))


def test_wrapped_heading_excludes_other_column_and_paragraph():
    rows = [
        (54, 48, "Cambria-Italic", BASE),
        (66, 48, "Cambria-Italic", RULE[len(BASE) :].strip()),
        (91, 48, "Cambria-Italic", "Another paragraph"),
    ]
    spans = {(6, 0): rows, (6, 1): [(54, 351, "Cambria-Italic", "Other column")]}
    title = " ".join(t for _, _, t in subtitle(H, spans))
    assert requirement(title) == ("restricted", "an Artist")
    assert requirement(BASE) == ("no_header_requirement", "")
    assert requirement(BASE + " (Requires Attunement)") == ("required", "")
    assert requirement(RULE[:-1]) is None
    assert requirement("") is None


def test_direct_full_fields_and_locator():
    edges = [link("item", "u")]
    result, _ = read(edges, {"u": UNIT + " — Body."})
    assert result["qualifier"] == "an Artist" and result["basis"] == "direct"
    assert not read(edges, {"u": UNIT}, heading=BASE)[0]
    assert not read(edges, {"u": UNIT.replace("Mirror", "Mirrors")})[0]
    assert not read(edges, {"u": UNIT}, page=7)[0]
    assert not read(edges, {})[0]
    with pytest.raises(Review, match="wrong source witness"):
        read(edges, {"u": UNIT}, source="different")


def test_pdf_anchor_requires_unique_same_page_match():
    edges = [link("item", "pdf:book:6:48")]
    assert read(edges, {"u": UNIT})[0]["basis"] == "header_only"
    assert not read(edges, {"u": UNIT, "v": UNIT})[0]
    assert not read(edges, {"u": UNIT}, page=7)[0]
    assert not read([link("item", "pdf:book:9:48")], {"u": UNIT})[0]


def test_sibling_requires_reciprocity_and_no_body():
    edges = [link("item", "table", "uses_concept"), link("table", "u")]
    assert not read(edges, {"u": UNIT})[0]
    edges.append(link("table", "item", "uses_concept"))
    assert read(edges, {"u": UNIT})[0]["basis"] == "reciprocal_header"
    assert not read(edges, {"u": UNIT + " — Body."})[0]
    edges.append(link("table", "v"))
    assert not read(edges, {"u": UNIT, "v": UNIT})[0]
