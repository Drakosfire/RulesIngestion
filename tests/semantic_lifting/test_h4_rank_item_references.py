"""A cited choice is display evidence. It cannot provide an action grant."""

import unittest
from unittest.mock import patch
from semantic_lifting.rank_item_references import reference, projection
from semantic_lifting.reviewed import canonical, digest, Review


def source(title="Borrowed Lamp", page=7, state="required"):
    witness = dict(title=title, page=page)
    node = dict(id="new", definition_witness=witness)
    contract = dict(subject="new", owner=digest(canonical(witness)))
    route = dict(state=state, evidence=digest(canonical(contract)))
    return ("new", node, contract, route, dict(new=route["evidence"]))


class References(unittest.TestCase):
    def test_unseen_heading_and_omission(self):
        self.assertEqual(reference(*source())["title"], "Borrowed Lamp")
        *args, _ = source(state="no_header_requirement")
        self.assertEqual(
            set(reference(*args, {})), {"evidence", "pdf_page", "title", "requirement"}
        )
        with self.assertRaisesRegex(Review, "mixed requirement"):
            reference(*source(state="no_header_requirement"))

    def test_mixed_join(self):
        key, node, contract, route, bindings = source()
        for update in [
            dict(id="x"),
            dict(definition_witness=dict(title="Borrowed Lamp", page=1)),
        ]:
            with self.assertRaisesRegex(Review, "mixed source"):
                reference(key, node | update, contract, route, bindings)
        with self.assertRaisesRegex(Review, "mixed source"):
            reference(key, node, contract | dict(extra=True), route, bindings)
        for mixed in [{}, dict(new="changed")]:
            with self.assertRaisesRegex(Review, "mixed requirement"):
                reference(key, node, contract, route, mixed)

    def test_bad_locator(self):
        for kw in [
            dict(page=True),
            dict(page=0),
            dict(title=""),
            dict(title=" leading"),
        ]:
            with self.assertRaisesRegex(Review, "missing locator"):
                reference(*source(**kw))

    def test_mixed_release(self):
        with (
            patch(
                "semantic_lifting.rank_item_references.compile_qualification",
                return_value={},
            ),
            patch(
                "semantic_lifting.rank_item_references.compile_lifecycle",
                return_value={},
            ),
        ):
            with self.assertRaisesRegex(Review, "wrong release"):
                projection(
                    None,
                    None,
                    dict(
                        recipient_requirements=digest(canonical({})),
                        instance_lifecycle="wrong",
                    ),
                )
