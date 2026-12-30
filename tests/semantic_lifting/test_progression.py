"""Use opaque source names and another advancement scale."""

from copy import deepcopy

import pytest

from evals.semantic_lifting.srd_effects.composition.foundations.rank_axes.link import (
    attach,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_axes.probe import (
    lookup,
)
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import Review, canonical, digest
from semantic_lifting.srd_program import Slice


def witness(axis, columns, rows):
    return dict(
        rows=rows,
        progression_witness=dict(
            columns=columns,
            axis=axis,
            count=len(rows),
            layout="row",
            absent=[],
            sentinel="-",
            rows_hash=digest(canonical(rows)),
        ),
    )


def graph():
    rules = {
        k: f"w{i}"
        for i, k in enumerate(
            (
                "aggregate",
                "threshold",
                "bonus",
                "inclusive",
                "local",
                "acquisition",
                "update",
            )
        )
    }
    spec = dict(
        root="pool",
        rules=rules,
        aggregate="sum",
        columns=dict(threshold="Marks", bonus="Edge"),
    )
    nodes = {v: {} for v in rules.values()}
    for k in ("bonus", "threshold"):
        nodes[rules[k]]["mechanics"] = dict(
            level_basis="total_character_level", table="pool"
        )
    nodes[rules["local"]]["mechanics"] = dict(level_basis="new_level_in_selected_class")
    nodes[rules["inclusive"]]["mechanics"] = dict(
        threshold_is_inclusive=True, table="pool"
    )
    nodes["pool"] = witness(
        "total",
        ["Rank", "Marks", "Edge"],
        [["1", "0", "+1"], ["2", "7", "+4"], ["3", "10", "+6"]],
    )
    edges = []
    for k in ("a", "b"):
        nodes[k] = dict(definition_witness=dict(family="class"))
        table = nodes[k + "_t"] = witness(
            "class",
            ["Rank", "Edge", "Step"],
            [["1", "+1", k], ["2", "+4", k * 2], ["3", "+6", k * 3]],
        )
        table["feature_index"] = dict(job=k)
        edges.append(dict(subject=k, predicate="uses_progression", object=k + "_t"))
    edges.extend(
        dict(subject=k, predicate="supported_by", object="source") for k in nodes
    )
    g = Slice(nodes, edges, {"source": {}})
    attach(g, spec)
    return g


def test_total_lookup_independent_of_order_and_source():
    g = graph()
    before = deepcopy(g)
    port = compile_ranks(g)["ports"]["progression"]
    assert g == before
    ranks = [("a", 2), ("b", 1)]
    assert (
        lookup(port, ranks)
        == lookup(port, ranks[::-1])
        == (dict(threshold=10, bonus=6), {"a": {"Step": "aa"}, "b": {"Step": "b"}})
    )
    for bad in (
        [],
        [("a", 1), ("a", 1)],
        [("a", 0)],
        [("a", True)],
        [("c", 1)],
        [("a", 2), ("b", 2)],
    ):
        with pytest.raises(Review):
            lookup(port, bad)


def test_reject_changed_sources():
    for mutation in (
        lambda g: g.evidence.clear(),
        lambda g: g.edges.append(g.edges[-1]),
        lambda g: g.nodes["pool"]["rows"][0].append("extra"),
        lambda g: g.nodes["pool"]["rank_policy"].update(aggregate="max"),
        lambda g: g.nodes["w1"]["mechanics"].update(level_basis="local"),
        lambda g: g.nodes["w3"]["mechanics"].update(threshold_is_inclusive=1),
        lambda g: g.nodes["b_t"]["progression_witness"].update(axis="combined"),
        lambda g: g.nodes["a_t"]["feature_index"].update(job="b"),
    ):
        g = graph()
        mutation(g)
        with pytest.raises(Review):
            compile_ranks(g)
