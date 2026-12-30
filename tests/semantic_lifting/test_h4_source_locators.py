"""Synthetic source, repeated passage and binding controls."""

import pytest
from semantic_lifting.reviewed import Review, digest
from semantic_lifting.srd_program import Slice
from evals.semantic_lifting.srd_effects.composition.foundations.source_locators.recover import (
    resolve,
    verify,
)


def fixture():
    obj = "pdf:rev:5:" + digest(b"token example")
    item = dict(kind="direct_pdf_anchor", pdf_page=5, text_anchor="token   example")
    report = dict(
        source=dict(sha256="rev"),
        evidence={obj: item},
        claims=[dict(node=dict(id="a"), support=[dict(evidence_id=obj, pdf_page=5)])],
    )
    delta = {"a": [dict(reference=obj, disposition="missing")]}
    return Slice(dict(a={}, b={}), [], {}), report, delta, obj, item


def test_recovery_never_promotes_a_locator():
    g, report, delta, obj, item = fixture()

    def read(page):
        return "token\nexample" if page == 5 else ""

    num, staged = resolve(g, report, delta, read)
    assert num == 1 and not g.edges
    g.edges.extend(staged)
    assert g.links("a", "located_by") == {obj}
    assert not g.links("a", "supported_by")
    with pytest.raises(Review):
        resolve(g, report, delta, read)
    delta["a"][0]["disposition"] = "locator"
    assert resolve(g, report, delta, read) == (1, [])


def test_anchor_must_be_unique_and_exact():
    g, report, delta, obj, item = fixture()
    for text in ["nothing", "token example and token example"]:
        with pytest.raises(Review):
            verify(obj, item, "rev", lambda p: text)
    for change in [
        dict(pdf_page=4),
        dict(text_anchor="other"),
        dict(kind="joined_replay_unit"),
    ]:
        with pytest.raises(Review):
            verify(obj, {**item, **change}, "rev", lambda p: "token example")
    with pytest.raises(Review):
        verify(obj, item, "other", lambda p: "token example")


def test_no_reassignment_or_repeat():
    g, report, delta, obj, item = fixture()
    with pytest.raises(Review):
        resolve(g, report, {"b": delta["a"]}, lambda p: "token example")
    with pytest.raises(Review):
        resolve(g, report, {"a": delta["a"] * 2}, lambda p: "token example")
    assert not g.edges
