"""Public synthetic evidence with unrelated property, source and observation names."""

from unittest import TestCase

from evals.semantic_lifting.srd_effects.composition.foundations.rank_item_modifiers.overlay import (
    enrich,
)
from semantic_lifting.items import extend
from semantic_lifting.reviewed import Slice


class ConditionalContribution(TestCase):
    def setUp(self):
        ids = ["token", "link", "alertness", "hand"]
        nodes = {k: dict(id=k) for k in ids}
        nodes["token"]["definition_witness"] = {"page": 12, "title": "Counter"}
        nodes["link"]["mechanics"] = {"unattuned_default": "nonmagical"}
        refs = dict(zip(ids, ["body", "rules", "score", "grasp"]))
        edges = [
            dict(subject=k, predicate="supported_by", object=v) for k, v in refs.items()
        ]
        edges.extend(
            [
                dict(subject="token", predicate="supported_by", object="heading"),
                dict(
                    subject="token",
                    predicate="item_requirement_evidence",
                    object="link",
                    state="required",
                    basis="direct",
                    evidence="heading",
                ),
                dict(subject="token", predicate="recipient_requirement", object="link"),
            ]
        )
        self.units = {k: k for k in [*refs.values(), "heading"]}
        self.graph = Slice(nodes, edges, {k: dict(pdf_page=12) for k in self.units})

    def compile(self, delta=-2, condition=False, target="alertness", tamper=None):
        graph = enrich(
            self.graph,
            self.units,
            dict(
                token=dict(
                    evidence="body",
                    relationships=[
                        dict(role="add:alertness", target=target, value=delta),
                        dict(role="when:burdened", target="hand", value=condition),
                    ],
                )
            ),
        )
        if tamper:
            tamper(graph)
        rows, holds = {}, {}
        extend(graph, self.units, "h4.action/1", rows, holds)
        self.assertEqual(len(rows) + len(holds), 1)
        return rows.get("token")

    def test_unrelated_signed_property(self):
        self.assertEqual(
            self.compile()["program"]["ports"]["item"]["modifiers"],
            dict(
                add=dict(alertness=-2), requirements=dict(burdened=False), attuned=True
            ),
        )

    def test_invalid_reviewed_types_and_targets(self):
        for delta in (0, False, True, 65536, 1.0, "2"):
            self.assertIsNone(self.compile(delta=delta))
        self.assertIsNone(self.compile(condition=1))
        self.assertIsNone(self.compile(target="link"))

    def test_no_relaxing_negative_guard_even_with_inventory_changed(self):
        def drop(g):
            g.edges[:] = [e for e in g.edges if e.get("item_role") != "when:burdened"]
            g.nodes["token"]["item_roles"].remove("when:burdened")

        self.assertIsNone(self.compile(tamper=drop))

    def test_missing_citation_and_replaced_title(self):
        self.assertIsNone(self.compile(tamper=lambda g: g.evidence.pop("score")))
        self.assertIsNone(
            self.compile(
                tamper=lambda g: g.nodes["token"].update(
                    definition_witness={"page": 12, "title": "Other"}
                )
            )
        )
