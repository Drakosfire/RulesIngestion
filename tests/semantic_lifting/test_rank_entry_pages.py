"""Exact PDF spans are required even with intact Stage B pages."""

import json
import blake3
import pytest
from semantic_lifting.reviewed import digest, Review
from semantic_lifting.srd_program import Slice
from extraction.unit_identity import compute_evidence_unit_id
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.physical import (
    bind,
    files,
)


@pytest.mark.parametrize(
    "change",
    ["ok", "start", "length", "subject", "wrong_page", "locator", "image", "text"],
)
def test_qualified_pages(tmp_path, monkeypatch, change):
    monkeypatch.setenv("STGB", str(tmp_path))
    g = Slice({"a": {}}, [], {})
    u = {}
    pages = []
    for page, start in [(24, 6), (25, 0)]:
        text = "title rule" if start else "continued"
        fields = dict(
            text=text,
            structural_path=["chapter"],
            page_fingerprint=str(page),
            source_line_start=1,
            source_line_end=1,
            unit_type="prose",
        )
        key = compute_evidence_unit_id(**fields)
        unit = dict(
            **fields, unit_id=key, content_hash=blake3.blake3(text.encode()).hexdigest()
        )
        raw = json.dumps(dict(units=[unit], gates_passed=True)).encode()
        stage, img = files(page).values()
        stage.parent.mkdir()
        stage.write_bytes(raw)
        img.write_bytes(b"img")
        locator = digest(text[start:].encode())
        pages.append(
            dict(
                page=page,
                stage_b=digest(raw),
                image=digest(b"img"),
                units=[key],
                fingerprint=str(page),
                anchor=digest(text.encode()),
                start=start,
                length=len(text) - start,
                locator=locator,
            )
        )
        g.edges.append(
            dict(
                subject="a", predicate="supported_by", object=f"pdf:e:{page}:{locator}"
            )
        )
    if change == "ok":
        bind(g, u, "a", "e", pages)
        assert g.links("a", "supported_by") == set(u) == set(g.evidence)
        assert len(g.links("a", "located_by")) == len(u) == 2
        return
    if change == "subject":
        g.edges[-1]["subject"] = "b"
    elif change == "text":
        stage.write_bytes(b"")
    elif change == "wrong_page":
        pages.reverse()
    elif change == "image":
        img.write_bytes(b"")
    elif change == "locator":
        pages[-1]["locator"] = "other"
    else:
        pages[-1][change] += 1
    with pytest.raises(Review):
        bind(g, u, "a", "e", pages)
    assert (
        not g.evidence
        and not u
        and all(e["predicate"] == "supported_by" for e in g.edges)
    )
