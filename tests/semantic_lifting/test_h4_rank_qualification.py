"""Recipient selectors are independent of names, actor state and item use."""

import pytest
from semantic_lifting.rank_qualification import compile_qualification
from semantic_lifting.reviewed import Review, Slice, canonical, digest
from semantic_lifting.rank_collections import proof


def graph():
    nodes = {
        "r": dict(required=True),
        "gift": dict(definition_witness=dict(page=10, title="Storm")),
    }
    header = dict(
        subject="gift",
        predicate="item_requirement_evidence",
        object="r",
        state="restricted",
        qualifier="reviewed",
        evidence="u",
    )
    obs = dict(
        subject="gift",
        predicate="recipient_fact",
        object="r",
        rule="r",
        field="guild",
        value="keepers",
    )
    g = Slice(
        nodes,
        [
            dict(subject="r", predicate="supported_by", object="v"),
            dict(subject="gift", predicate="uses_concept", object="r"),
            header,
            obs,
        ],
        {"u": dict(pdf_page=10), "v": {}},
    )
    contract = dict(
        subject="gift",
        predicate="recipient_requirement",
        object="r",
        basis=proof(g, {"r"}),
        source_hash=digest(b"heading"),
        owner=digest(canonical(nodes["gift"]["definition_witness"])),
        witness=digest(canonical(header)),
        alternatives=digest(canonical([obs])),
    )
    g.edges.append(contract)
    return g


def compile_routes(g):
    return compile_qualification(g, {"u": "heading", "v": "rule"})["ports"][
        "recipient_requirements"
    ]["routes"]


def test_external_vocabulary():
    g = graph()
    routes = compile_routes(g)
    assert routes["gift"]["selectors"] == [
        dict(
            source="gift",
            kind="guild",
            provider="r",
            rule="r",
            tests=[["eq", "value", "keepers"]],
        )
    ]
    g.edges.reverse()
    assert compile_routes(g) == routes


@pytest.mark.parametrize(
    "mutation",
    [
        lambda g: g.nodes["r"].update(required=False),
        lambda g: g.nodes["gift"]["definition_witness"].update(title="Other"),
        lambda g: g.edges.pop(1),
        lambda g: g.edges.pop(3),
        lambda g: g.edges.append(g.edges[3]),
        lambda g: g.edges[3].update(field="rank"),
        lambda g: g.edges[3].update(value="friends"),
        lambda g: g.edges[2].update(qualifier=""),
        lambda g: g.evidence.pop("v"),
        lambda g: g.evidence["u"].update(pdf_page=12),
    ],
)
def test_refuse_changed_proof(mutation):
    g = graph()
    mutation(g)
    with pytest.raises(Review):
        compile_routes(g)
