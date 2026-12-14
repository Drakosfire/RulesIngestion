import pytest

pytest.importorskip("docling_core")
from docling_core.types.doc import (
    BoundingBox, ContentLayer, DoclingDocument, ProvenanceItem, TableData,
)

from scripts.docling_sections import section_index


def span(page):
    return ProvenanceItem(page_no=page, charspan=(0, 2), bbox=BoundingBox(l=1, t=20, r=9, b=8))


def test_identical_labels_keep_distinct_ids_and_exclusive_boundaries():
    doc = DoclingDocument(name="test")
    first = doc.add_heading("Same")
    inner = doc.add_heading("Same")
    word = doc.add_text(label="text", text="body")
    last = doc.add_heading("Next")
    original = doc.model_dump()
    flat = section_index(doc)
    nested = section_index(doc, {first.self_ref: 1, inner.self_ref: 4, last.self_ref: 1})
    assert nested.ancestors[word.self_ref] == (first.self_ref, inner.self_ref)
    assert nested.stop_before[first.self_ref] == nested.stop_before[inner.self_ref] == last.self_ref
    assert nested.stop_before[last.self_ref] is None
    assert nested.review(first.self_ref, flat).boundary_conflict
    assert nested.review(inner.self_ref, flat).state == "conflicting"
    assert nested.review(word.self_ref, flat).local == (inner.self_ref,)
    assert doc.model_dump() == original


def test_native_items_preserve_container_links_furniture_and_missing_printed_labels():
    doc = DoclingDocument(name="test")
    image = doc.add_picture()
    heading = doc.add_heading("Inside", parent=image)
    text = doc.add_text(label="text", text="abcd", parent=image, prov=span(2))
    text.prov.append(span(3).model_copy(update={"charspan": (2, 4)}))
    footer = doc.add_text(label="page_footer", text="iv", prov=span(2), content_layer=ContentLayer.FURNITURE)
    caption = doc.add_text(label="caption", text="Table")
    table = doc.add_table(data=TableData(), caption=caption)
    note = doc.add_text(label="footnote", text="Note")
    table.footnotes.append(note.get_ref())
    idx = section_index(doc)
    item, path, spans = idx.locate(text.self_ref, printed={2: "iv"})
    assert item.parent.cref == image.self_ref
    assert path == (heading,)
    assert spans == ((text.prov[0], "iv"), (text.prov[1], None))
    assert idx.furniture[2] == (footer.self_ref,)
    assert idx.ancestors[footer.self_ref] == ()
    native, _, _ = idx.locate(table.self_ref)
    assert native.captions[0].resolve(doc) == caption
    assert native.footnotes[0].resolve(doc) == note


def test_reject_incomplete_or_foreign_level_sets_and_cross_document_comparison():
    doc = DoclingDocument(name="test")
    ref = doc.add_heading("Heading").self_ref
    for levels in ({}, {ref: 0}, {ref: 101}, {ref: True}, {ref: 1, "#/texts/7": 2}):
        with pytest.raises(ValueError):
            section_index(doc, levels)
    with pytest.raises(ValueError, match="same native document"):
        section_index(doc).review(ref, section_index(doc.model_copy(deep=True)))
    with pytest.raises(KeyError):
        section_index(doc).locate("#/texts/7")


def test_review_separates_publisher_edges_from_inferred_context():
    doc = DoclingDocument(name="test")
    lead = doc.add_text(label="text", text="Opening").self_ref
    first = doc.add_heading("First").self_ref
    part = doc.add_heading("Part", level=2).self_ref
    leaf = doc.add_heading("Leaf", level=3).self_ref
    body = doc.add_text(label="text", text="Body").self_ref
    ix = section_index(doc)
    alt = section_index(doc, {first: 1, part: 1, leaf: 3})
    assert ix.review(lead, alt).state == "unresolved"
    assert ix.review(leaf, ix, publisher={leaf: part}).state == "observed"
    assert ix.review(body, ix).state == "inferred"
    result = ix.review(body, alt, publisher={leaf: part})
    assert result.state == "conflicting"
    assert result.local == (part, leaf)
    assert result.observations == ((part, leaf),)
    assert result.candidate == (first, part, leaf)
    assert result.alternate == (part, leaf)
    assert ix.review(body, ix, publisher={leaf: first}).local == (leaf,)
    assert ix.review(body, ix, publisher={body: first}).local == ()
    with pytest.raises(ValueError):
        ix.review(body, ix, publisher={body: body})
