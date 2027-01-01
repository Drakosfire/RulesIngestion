"""Synthetic owners exercise the compiler without the source graph."""

from copy import deepcopy

import pytest

from semantic_lifting.reviewed import Slice, Review, canonical, digest
from semantic_lifting.repeated_offers import extend
from evals.semantic_lifting.srd_effects.composition.foundations.repeated_offers.overlay import (
    enrich,
    quantity,
)


def fixture():
    nodes = {
        key: dict(id=key)
        for key in ["station", "launch", "beam", "access", "currency", "pattern"]
    }
    nodes["station"]["definition_witness"] = dict(source="manual")
    nodes["access"]["mechanics"] = dict(listed_actions_supplement_general=True)
    nodes["launch"]["component_witnesses"] = [
        dict(page=5, x=6, y=7, owner="station", section="Actions")
    ]
    nodes["beam"]["strike_source"] = "manual"
    edges = [
        dict(subject=k, predicate="supported_by", object="pdf:manual:" + k)
        for k in nodes
    ]
    edges.append(dict(subject="launch", predicate="component_of", object="station"))
    edges.extend(
        dict(subject="launch", predicate="uses_concept", object=k)
        for k in ["beam", "pattern"]
    )
    policy = dict(
        activation="pattern",
        payment="currency",
        permission="access",
        cost=dict(pool="energy", amount=3),
        terms=dict(payment="once", selection="per_use"),
    )
    graph = enrich(
        Slice(nodes, edges, {}),
        {},
        "manual",
        policy,
        {"5@6,7": dict(attack="beam", count=5)},
    )
    body = dict(
        schema="x",
        held=[],
        ports=dict(
            offer=dict(profile=dict(owner="station"), cost=deepcopy(policy["cost"]))
        ),
    )
    rows = dict(
        beam=dict(
            program=body, sha256=digest(canonical(body)), proof=[{"evidence": "child"}]
        )
    )
    return graph, rows


def test_quantity_reuses_all_prior_shapes_and_refuses_ambiguity():
    for terms in [
        dict(attack="beam", count=2),
        dict(options=[["beam", "beam"]], owner="a"),
        dict(multiattack=dict(z="beam", z_count=2)),
    ]:
        assert quantity(terms, "a") == ("beam", 2)
    for bad in [
        dict(count=True, attack="beam"),
        dict(options=[["beam", "flare"]], owner="a"),
        dict(options=[["beam"]], owner="b"),
        dict(multiattack=dict(z="beam", z_count=2, extra=True)),
    ]:
        with pytest.raises(Review):
            quantity(bad, "a")


def test_one_parent_references_the_independent_program():
    graph, rows = fixture()
    before = deepcopy(rows["beam"])
    holds = {}
    extend(graph, {}, "x", rows, holds)
    assert rows["beam"] == before and holds["launch"] == {}
    assert rows["launch"]["program"]["ports"] == dict(
        offer=dict(
            cost={"pool": "energy", "amount": 3},
            sequence=dict(
                owner="station", child="beam", sha256=before["sha256"], count=5
            ),
        )
    )
    assert rows["launch"]["proof"][-1] == before["proof"][0]


@pytest.mark.parametrize(
    "issue",
    [
        "no_child",
        "body",
        "owner",
        "payment",
        "held",
        "source",
        "relationship",
        "approval",
    ],
)
def test_stale_or_unavailable_child_never_creates_a_parent(issue):
    graph, rows = fixture()
    body = rows["beam"]["program"]
    term = body["ports"]["offer"]
    if issue == "no_child":
        rows.clear()
    elif issue == "body":
        term["profile"]["rating"] = 4
    elif issue in {"owner", "payment", "held"}:
        if issue == "owner":
            term["profile"]["owner"] = "foreign"
        elif issue == "payment":
            term["cost"]["amount"] = 4
        else:
            body["held"] = ["exception"]
        rows["beam"]["sha256"] = digest(canonical(body))
    elif issue == "source":
        graph.nodes["beam"]["strike_source"] = "other"
    elif issue == "relationship":
        next(e for e in graph.edges if e.get("sequence_role") == "child")["terms"][
            "count"
        ] = 7
    else:
        del graph.nodes["launch"]["sequence_review"]
    holds = {}
    extend(graph, {}, "x", rows, holds)
    assert "launch" not in rows and holds["launch"]
