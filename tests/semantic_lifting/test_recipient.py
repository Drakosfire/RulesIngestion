from copy import deepcopy
import pytest
from semantic_lifting.recipient import join_headers, discover
from semantic_lifting.reviewed import Review, digest
from semantic_lifting.srd_program import Slice


def test_split_requires_both_anchors_and_preserves_provenance():
    units = {
        "title": "X — Level",
        "header": "Range Components: V",
        "body": "Choose one. Then roll.",
    }
    refs = [
        f"pdf:book:{i}:" + digest(t.encode())
        for i, t in enumerate(["X Level Range", "Components: V Choose one."], 1)
    ]
    item = dict(subject="x", header="header", locators=refs)
    edges = [
        dict(subject="x", predicate="supported_by", object=k) for k in refs + ["title"]
    ]
    edges.extend(
        [
            dict(
                subject="x", predicate="uses_concept", role="recurring_save", object="y"
            ),
            dict(subject="y", predicate="supported_by", object="body"),
        ]
    )
    graph = Slice(
        {}, edges, {"header": {}, "title": {"pdf_page": 1}, "body": {"pdf_page": 2}}
    )
    before = deepcopy(edges)
    bound = join_headers(graph, [item], units, "book")
    assert bound.links("x", "located_by") == set(refs)
    assert bound.links("x", "supported_by") == {"title", "header"}
    assert edges == before
    with pytest.raises(Review):
        join_headers(graph, [item], dict(units, body="Other. Then roll."), "book")
    assert discover(graph, ["y"], units) == {}
