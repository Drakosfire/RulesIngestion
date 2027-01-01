"""Attack diagnostics are offline and cannot grant a strike."""

from unittest import TestCase

from evals.semantic_lifting.srd_effects.composition.foundations.printed_attacks.audit import (
    assess,
    reading_order,
    distance,
    damage_value,
)
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


class PrintedAttack(TestCase):
    hit = "Melee Attack Roll: +3, reach 5 ft. Hit: 4 (1d6 + 1) Cold damage."
    fields = {
        "attack_bonus": 3,
        "range": 5,
        "damage": {"type": "Cold", "amount": 4, "dice": "1d6+1"},
    }

    def test_timing_and_context(self):
        row = assess(self.hit, self.fields, False)
        self.assertEqual(
            row,
            dict(
                mode="melee",
                form="dice",
                context="simple",
                bonus="match",
                damage="match",
                distance="match",
            ),
        )
        self.assertEqual(
            assess(self.hit + " On a hit, push.", self.fields, False)["context"],
            "review",
        )
        extra = self.hit[:-1] + " plus 2 (1d4) Cold damage."
        self.assertEqual(assess(extra, self.fields, False)["context"], "two_parts")
        later = dict(self.fields, damage_event="turn_starts")
        self.assertEqual(assess(self.hit, later, False)["damage"], "other_event")
        self.assertEqual(assess(self.hit, self.fields, True)["damage"], "shared")
        self.assertEqual(assess(self.hit, {}, False)["bonus"], "absent")
        self.assertEqual(
            assess("When an attack roll hits.", self.fields, False), {"mode": "other"}
        )

    def test_fixed_is_explicit(self):
        text = self.hit.replace(" (1d6 + 1)", "")
        dmg = self.fields["damage"]
        self.assertEqual(assess(text, self.fields, False)["damage"], "conflict")
        self.assertEqual(
            assess(text, dict(self.fields, damage=dict(dmg, dice=None)), False)[
                "damage"
            ],
            "match",
        )
        self.assertIsNone(damage_value(dict(type="Cold", amount=4)))
        self.assertIsNone(damage_value(dict(dmg, amount=True)))
        self.assertEqual(
            assess(text, dict(self.fields, attack_bonus=True), False)["bonus"], "review"
        )

    def test_range_and_reach(self):
        prefix = "reach 5 ft. or range 30/60 ft."
        ranges = {"melee": [5], "ranged": [30, 60]}
        self.assertEqual(distance(dict(ranges=ranges), "melee+ranged", prefix), "match")
        for bad in (
            dict(range=30),
            dict(ranges=ranges, reach=5),
            dict(range=30, range_ft=60),
        ):
            self.assertEqual(distance(bad, "melee+ranged", prefix), "review")

    def test_font_offsets_do_not_move_hit_ahead_of_bonus(self):
        pieces = [(1, 100, 52), (1, 120, 51), (1, 62, 62), (1, 340, 46)]
        self.assertEqual(list(reading_order(pieces)), pieces)

    def test_reverse_only_the_screen(self):
        from tests.semantic_lifting.attack_history import before_sequences
        rows = before_sequences(c.read(c.CATALOG, "id"))
        marked = {
            k
            for k, r in rows.items()
            if r["related_capability"].startswith("printed attack ")
        }
        self.assertEqual(len(marked), 429)
        self.assertTrue(all(rows[k]["status"] == "unassessed" for k in marked))
        self.assertIn(
            "first damage other_event",
            rows["stirge_proboscis_330"]["related_capability"],
        )
        self.assertIn(
            "bonus shared", rows["draconic_spirit_actions"]["related_capability"]
        )
        self.assertIn(
            "distance match", rows["skeleton_sword_326"]["related_capability"]
        )
        for k in marked:
            rows[k]["related_capability"] = ""
        self.assertEqual(c.printed_attacks(rows), c.read(c.CATALOG, "id"))
        with self.assertRaisesRegex(ValueError, "printed attacks baseline"):
            c.printed_attacks(rows)
