"""Check historical data and experiment invariants without the private SRD."""

import json
import unittest
from copy import deepcopy
from evals.semantic_lifting.srd_effects.composition.occurrences.transfer import graph
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog
from semantic_lifting.srd_program import Slice, Review
from semantic_lifting import areas, exposures


class Transfer(unittest.TestCase):
    def test_reference_and_input_chain(self):
        here = graph.HERE
        control = json.loads((here.parent / "transfer.json").read_text())["freeze"]
        primary = json.loads((here / "plan.json").read_text())
        extra = json.loads((here / "aliases.json").read_text())
        pins = primary["freeze"]
        self.assertEqual({k: pins[k] for k in control}, control)
        self.assertEqual(pins["reference"], catalog.OCCURRENCES)
        self.assertEqual(primary["evidence_sha256"], catalog.OCCURRENCES)
        self.assertEqual(
            extra["freeze"], pins | {"alias_runner": extra["freeze"]["alias_runner"]}
        )
        for name, key in (
            ("graph.py", "transform"),
            ("study.py", "experiment"),
            ("bindings.json", "bindings"),
            ("aliases.py", "alias_runner"),
        ):
            catalog.verified(here / name, extra["freeze"][key])
        catalog.verified(here.parent.parent / "held/assertions.psv", pins["proposal"])

    def test_restore_fields_and_relationships(self):
        g = Slice({}, [], {})
        for k, o, section, name, v in [
            (
                "spell_web",
                "spell_web_restraint",
                "semantics",
                "on_failure",
                "grant_condition",
            ),
            (
                graph.CONTROL,
                graph.CONTROL + "_damage",
                "mechanics",
                "persistent_zone",
                True,
            ),
        ]:
            g.nodes[o] = {section: {name: v}}
            g.edges.extend(
                [
                    dict(subject=k, predicate="has_rule", object=o),
                    dict(subject=o, predicate="supported_by", object="e"),
                ]
            )
        before = deepcopy(g.nodes)
        changes = graph.withdraw(g, ["spell_web", graph.CONTROL])
        self.assertTrue(all(not n for n in g.nodes.values()))
        graph.restore(g, changes)
        self.assertEqual(before, g.nodes)
        with self.assertRaisesRegex(Review, "collision"):
            graph.restore(g, changes)
        g.edges.pop()
        with self.assertRaisesRegex(Review, "unmatched proposal"):
            graph.withdraw(g, [graph.CONTROL])

    def test_damage_basis_cannot_scale_the_sphere(self):
        facts = dict(shape="sphere", radius_feet=20, base_slot=5, extra_dice_per_slot=1)
        with self.subTest("damage basis does not imply radius growth"):
            self.assertEqual(areas.geometry(facts.copy(), 5)["radius"], 20)
        facts["base_slot_level"] = facts.pop("base_slot")
        self.assertEqual(
            areas.geometry(facts, 5), dict(kind="sphere", radius=20, visible=False)
        )
        self.assertEqual(facts, dict(base_slot_level=5, extra_dice_per_slot=1))

    def test_one_schedule_for_all_three_events(self):
        data = json.loads((graph.HERE / "bindings.json").read_text())
        self.assertEqual(len(data), 6)
        control = data[graph.CONTROL]
        self.assertEqual(control["area"][1]["obscurement"], "Lightly Obscured")
        self.assertEqual(
            exposures.schedule(control["damage"][1]),
            dict(when=["end", "first_entry", "initial"], once=True),
        )
        movement = data["spell_incendiary_cloud"]["damage"][1]
        self.assertEqual(
            exposures.schedule(movement.copy()),
            dict(when=["crossing", "end", "entry", "initial"], once=True),
        )
        with self.assertRaisesRegex(Review, "event binding"):
            exposures.schedule(movement | {"events": ["unsupported"]})
