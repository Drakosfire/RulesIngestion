import json

import pytest
from semantic_lifting.rank_selections import compile_choices
from semantic_lifting.reviewed import canonical, digest, Review
from semantic_lifting.srd_program import Slice
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_opaque_choice_ownership():
    scope = dict(level_basis="individual_class_level")
    higher = dict(grants_prepared_spells=False)
    rule = dict(table="grid", requires_book_membership=True)
    rows = [["Pilot's Spark", "Weather"]]
    witness = dict(size=1, rows_hash=digest(canonical(rows)), legend="index")
    nodes = {
        "a": dict(rank_policy=dict(selection=dict(scope="b", higher="c", count=1))),
        "b": dict(mechanics=scope),
        "c": dict(mechanics=higher),
        "index": {},
        "rule": dict(mechanics=rule),
        "list": dict(rows=rows, selection_witness=witness, list_tier=1),
        "spark": dict(
            name="Pilot’s Spark",
            classes=["pilot"],
            level=1,
            school="Weather",
            definition_witness={"family": "spell"},
        ),
    }
    limit = dict(
        subject="pilot",
        object="rule",
        predicate="selection_limits",
        prepared="choice",
        cantrips=None,
        legend="index",
        rule_hash=digest(canonical(rule)),
    )
    mapping = dict(subject="list", object="pilot", predicate="class_list_for")
    member = dict(
        subject="list",
        object="spark",
        predicate="uses_concept",
        role="listed_spell_identity_not_grant_or_preparation",
    )
    graph = Slice(nodes, [mapping, member, limit], {})
    port = dict(
        tracks={"pilot": dict(table="grid", rows=[{"choice": "2"}])},
        pools=dict(sources={"pilot": {}}, independent={}),
    )

    def lower():
        return compile_choices(graph, "a", port, nodes.__getitem__)["sources"]["pilot"]

    assert lower()["options"] == {"spark": 1}
    assert lower()["requires_collection"]
    graph.edges.append(mapping)
    with pytest.raises(Review):
        lower()
    graph.edges.pop()
    nodes["spark"]["school"] = "Sea"
    with pytest.raises(Review, match="empty provider"):
        lower()
    nodes["spark"]["school"] = "Weather"
    rule.clear()
    with pytest.raises(Review):
        lower()


def test_coverage():
    artifact = c.HERE.parent / "foundations/rank_selections/summary.json"
    report = json.loads(
        c.verified(
            artifact, "2ae63cb278e281aa39f2203cac069b318eb7de5e96442b716019bb47c615682b"
        )
    )
    s = report["stats"]
    assert (s["headers"], s["membership"], s["agreed"], s["held_pairs"]) == (
        339,
        875,
        872,
        7,
    )
    assert s["limits"] == 20 * (s["controls"] + s["transfer"]) == 160
    assert (
        s["tiers"]
        == sum(
            s[k]
            for k in [
                "outside",
                "cantrip",
                "higher",
                "collection",
                "ordinary",
                "missing_row",
                "conflicting_classification",
            ]
        )
        == 54240
    )
    assert (s["anchors"], s["parity"], s["invalid"]) == (7, 174, 8)
