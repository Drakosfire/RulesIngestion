from copy import deepcopy
from hashlib import sha256

import pytest

from extraction.native_evidence import bind, enrich, reconcile
from extraction.native_source import build


def source():
    texts = []
    for i, (label, text) in enumerate([("section_header", "First"), ("text", "é and é"),
                                         ("section_header", "Second"), ("text", "Second note")]):
        page = 1 if i < 2 else 2
        texts.append(dict(self_ref=f"#/texts/{i}", label=label, text=text,
                          parent={"$ref": "#/body"},
                          prov=[dict(page_no=page, bbox=dict(l=1, r=2), charspan=[0, len(text)])]))
    doc = dict(texts=texts, pages={"1": {}, "2": {}},
               body=dict(children=[{"$ref": t["self_ref"]} for t in texts]))
    return build(doc, "Book", "revision", "digest", {"1": "iii"})


def test_repeated_quote_requires_offset_and_exact_bytes():
    index = source()
    citation = dict(key="#/texts/1@0", quote="é")
    with pytest.raises(ValueError, match="Ambiguous"):
        bind(index, 1, citation)
    result = bind(index, 1, dict(citation, offset=6))
    assert result["chars"] == [6, 7] and result["utf8"] == [7, 9]
    assert result["physical"] == 1 and result["printed"] == "iii"
    assert result["sha256"] == sha256("é".encode()).hexdigest()
    with pytest.raises(ValueError):
        bind(index, 2, dict(citation, offset=6))


def test_dependencies_and_rejection_isolation():
    index = enrich(source())
    citation = dict(key="#/texts/1@0", quote="and")
    def claim(*refs):
        return dict(assertion="as printed", evidence=[citation], refs=list(refs))

    records = dict(a=claim(), b=claim("a"), c=claim("b", "a"), d=claim("e"), e=claim("d"),
                   f=claim("e"), g=claim("x"), x=dict(evidence=[]), invalid=claim("missing"))
    packet = dict(source=index["source"], page=1, records=records)
    before = deepcopy(packet)
    result = reconcile(index, packet)
    assert set(result["bound"]) == {"a", "b", "c"}
    assert result["bound"]["c"]["closure"] == ["a", "b"]
    assert set(result["rejected"]) == set(records)-{"a", "b", "c"}
    assert packet == before
    with pytest.raises(ValueError):
        reconcile(index, dict(packet, source=dict(index["source"], version="other")))


def test_ancestors_do_not_establish_ownership_or_continuity():
    index = source()
    key = "#/texts/3@0"
    structure = dict(source=index["source"], uncertain=[key],
                     paths={key: ["#/texts/0@0", "#/texts/2@0"]},
                     continuations=[["#/texts/1@0", key]])
    item = enrich(index, structure)["items"][key]
    assert item["headings"] == structure["paths"][key]
    assert item["continuations"] == ["#/texts/1@0"]
    assert item["parent"] is None and item["owner"] is None
    assert not item["governing_candidates"]
    with pytest.raises(ValueError):
        enrich(index, dict(structure, source={}))


def test_no_column_or_embedded_parent():
    index = source()
    index["items"]["#/texts/1@0"]["box"] = dict(l=5, r=6)
    index["items"]["#/texts/3@0"]["container"] = "#/pictures/0"
    enrich(index)
    for key in ["#/texts/1@0", "#/texts/3@0"]:
        assert index["items"][key]["parent"] is None
        assert index["items"][key]["owner"] is None
        assert not index["items"][key]["governing_candidates"]


def test_bad_cell_does_not_hide_other_records():
    index = source()
    base = "#/tables/0@0"
    index["items"][base] = dict(index["items"]["#/texts/1@0"], kind="table", text="")
    index["pages"][1].append(base)
    cell = dict(start_row_offset_idx=0, end_row_offset_idx=1,
                start_col_offset_idx=0, end_col_offset_idx=1, text="one")
    index["tables"][base] = dict(cells=[cell], issues=["unverified_header"])
    good = dict(evidence=[dict(key=base+"::0", quote="one")])
    bad = dict(evidence=[dict(key=base+"::-1", quote="one")])
    packet = dict(source=index["source"], page=1, records=dict(good=good, bad=bad))
    result = reconcile(index, packet)
    assert result["bound"]["good"]["citations"][0]["bounds"] == (0, 1, 0, 1)
    assert "bad" in result["rejected"]
    assert dict(kind="structural", key=base) in result["alerts"]
    index["tables"][base]["issues"] = ["overlap"]
    assert not reconcile(index, packet)["bound"]


def test_named_mention_does_not_hide_a_column_note():
    index = source()
    index["items"]["#/texts/1@0"]["text"] = "See First."
    index["items"]["#/texts/3@0"]["text"] = "Length and Width are approximate."
    index["items"]["#/texts/3@0"]["page"] = 1
    index["pages"][1].append("#/texts/3@0")
    grid = dict(heading="#/texts/0@0", cells=[{"text": "Length"}, {"text": "Width"}],
                headers=[[0], [1]], entries=[{"cells": [], "column": 0}])
    index["tables"]["#/texts/0@0"] = grid
    enrich(index)
    assert grid["note_candidates"] == ["#/texts/1@0", "#/texts/3@0"]


def test_paired_check_requires_ancestor_order():
    from scripts.replay_native_evidence import verify_record

    index = source()
    k = "#/texts/3@0"
    item = index["items"][k]
    item["headings"] = ["#/texts/0@0", "#/texts/2@0"]
    old = dict(paths={k: [(1, 1, "#/texts/0@0", "First"),
                          (2, 1, "#/texts/2@0", "Second")]}, closure=[], local=[])
    record = dict(closure=[], citations=[])
    assert verify_record(index, record, old)
    item["headings"].reverse()
    assert not verify_record(index, record, old)
