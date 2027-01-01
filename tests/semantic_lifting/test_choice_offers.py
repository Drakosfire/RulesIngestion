"""Alternative payloads from a synthetic station, without SRD identities."""

from copy import deepcopy
from itertools import product
import pytest

from semantic_lifting.reviewed import Review, Slice, digest, canonical
from semantic_lifting.repeated_offers import independent_choices, extend
from evals.semantic_lifting.srd_effects.composition.foundations.choice_offers.overlay import (
    enrich,
)
from tests.semantic_lifting.test_repeated_offers import fixture


def test_free_selection_requires_complete_orders_not_just_counts():
    keys = ["blue", "amber", "pink"]
    orders = list(map(list, product(keys, repeat=3)))
    assert independent_choices(dict(owner="a", options=orders), "a") == (
        sorted(keys),
        3,
    )
    for invalid in (
        orders[1:],
        orders + [orders[0]],
        orders[:1],
        [*orders[:-1], ["blue"]],
        [*orders[:-1], orders[0]],
    ):
        with pytest.raises(Review):
            independent_choices(dict(owner="a", options=invalid), "a")
    for choice in (
        dict(choices=keys, count=True),
        dict(choices=["a", "a"], count=2),
        dict(owner="b", options=orders),
        dict(choices=keys, count=2, quota=1),
    ):
        with pytest.raises(Review):
            independent_choices(choice, "a")


def example():
    old, rows = fixture()
    nodes = deepcopy(old.nodes)
    for k in ("sequence_source", "sequence_review", "mechanics"):
        del nodes["launch"][k]
    nodes["pulse"] = dict(id="pulse", strike_source="manual")
    nodes["page"] = dict(id="page")
    nodes["launch"]["mechanics"] = dict(
        owner="page", options=list(map(list, product(["pulse", "beam"], repeat=2)))
    )
    edges = [e for e in old.edges if e["predicate"] == "supported_by"]
    for k in ("page", "pulse"):
        edges.append(
            dict(subject=k, predicate="supported_by", object="pdf:manual:" + k)
        )
    for k in ("launch", "pulse", "beam"):
        edges.append(
            dict(
                subject=k,
                predicate="component_of",
                object="station",
                basis="printed_statblock",
            )
        )
    edges.append(
        dict(
            subject="page", predicate="evidence_for", object="station", basis="context"
        )
    )
    for root, keys in [
        ("launch", ["beam", "pulse", "pattern"]),
        ("station", ["launch", "page", "beam", "pulse"]),
        ("page", ["launch", "pulse", "beam"]),
    ]:
        edges.extend(
            dict(subject=root, predicate="uses_concept", object=k) for k in keys
        )
    rows["pulse"] = deepcopy(rows["beam"])
    policy = dict(
        activation="pattern",
        permission="access",
        payment="currency",
        cost=dict(pool="energy", amount=3),
        terms=dict(payment="once", selection="per_use"),
    )
    return enrich(Slice(nodes, edges, {}), {}, "manual", policy, {"5@6,7": {}}), rows


@pytest.mark.parametrize(
    "issue",
    [
        "valid",
        "missing",
        "foreign",
        "ambiguous",
        "qualified",
        "stale",
        "price",
        "wrong_owner",
    ],
)
def test_section_does_not_replace_owner(issue):
    graph, rows = example()
    if issue == "missing":
        graph.edges[:] = [e for e in graph.edges if e["predicate"] != "evidence_for"]
    if issue == "ambiguous":
        graph.edges.append(
            dict(
                subject="page",
                predicate="evidence_for",
                object="pulse",
                basis="context",
            )
        )
    if issue == "foreign":
        graph.nodes["page"]["definition_witness"] = {"source": "manual"}
    if issue == "qualified":
        next(e for e in graph.edges if e.get("sequence_role") == "choice")["terms"][
            "only"
        ] = True
    if issue == "stale":
        rows["pulse"]["sha256"] = "0" * 64
    if issue in ("price", "wrong_owner"):
        row = rows["pulse"]
        offer = row["program"]["ports"]["offer"]
        if issue == "price":
            offer["cost"]["amount"] = 5
        else:
            offer["profile"]["owner"] = "page"
        row["sha256"] = digest(canonical(row["program"]))
    holds = {}
    extend(graph, {}, "x", rows, holds)
    if issue == "valid":
        offer = rows["launch"]["program"]["ports"]["offer"]
        assert offer["sequence"] == dict(
            count=2,
            owner="station",
            choices={k: rows[k]["sha256"] for k in ("beam", "pulse")},
        )
        assert offer["cost"] == dict(pool="energy", amount=3)
    else:
        assert "launch" not in rows and holds["launch"]
