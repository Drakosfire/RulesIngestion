"""Negative controls for the research fixtures. No World, server or inference."""

import unittest
from dataclasses import replace

from builds import PARTY
from sheets import derive, routes, validate
from vocabulary import OPS, Obligation, contrast, shared_example, verify_options


class Checks(unittest.TestCase):
    def test_sample(self):
        self.assertEqual(
            [(x["hp"], x["ac"], x["initiative"]) for x in self.sheets],
            [
                (12, 17, 4),
                (10, 14, 3),
                (14, 14, 2),
                (10, 15, 5),
                (12, 14, 5),
                (12, 16, 0),
                (8, 12, 4),
                (11, 16, 0),
                (10, 14, 5),
                (9, 13, 2),
                (7, 12, 2),
                (9, 13, 2),
            ],
        )
        for s in self.sheets:
            self.assertEqual(len(s["skill_values"]), 18)
            self.assertEqual(len(s["saves"]), 6)
        self.assertEqual(self.sheets[1]["passive"], 16)
        self.assertEqual(self.sheets[6]["gp"], 76)
        self.assertEqual(self.sheets[3]["ac"], 15)
        self.assertEqual(self.spells["Guidance"]["components"], "V, S")
        self.assertEqual(self.sheets[9]["grants"][1]["dc"], 13)

    def test_fail_closed(self):
        for index, patch in [
            (0, dict(array="15 15 13 12 10 8")),
            (2, dict(increases="SS")),
            (3, dict(increases="SH")),
            (1, dict(skills="Stealth Perception Stealth Nature")),
            (6, dict(kit="Chain_Mail Spellbook")),
            (5, dict(kit="Chain_Mail Mace Handaxe")),
            (4, dict(kit="Shortbow Dagger")),
            (6, dict(extra="Detect_Magic Sleep")),
            (1, dict(master="Mace Shortbow")),
            (6, dict(prepared="Bless Mage_Armor Thunderwave Shield")),
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                derive(replace(PARTY[index], **patch), self.book, self.spells)
        with self.assertRaises(ValueError):
            validate(self.sheets[:-1] + self.sheets[:1])

    def test_contrast(self):
        self.assertEqual({op for row in contrast() for op in row.operations}, set(OPS))
        with self.assertRaises(ValueError):
            Obligation("a", "b", "c", ("unknown",), "d")
        opts = shared_example()
        self.assertEqual(len({o.account for o in opts}), 1)
        for bad in (
            opts * 2,
            [replace(opts[0], units=4)],
            [replace(opts[0], account="personal")],
        ):
            with self.assertRaises(ValueError):
                verify_options({"crew": 3}, bad)

    def test_two_grants(self):
        methods = routes(self.sheets[8])
        self.assertEqual(methods["capacities"], {"slots": 2, "Forest Gnome": 2})
        self.assertEqual(
            {
                (x["provider"], x["account"])
                for x in methods["options"]
                if x["capability"] == "Speak_with_Animals"
            },
            {
                ("Druidic", "slots"),
                ("Forest Gnome", "slots"),
                ("Forest Gnome", "Forest Gnome"),
            },
        )
        self.assertFalse(
            any(
                x["capability"] == "Burning_Hands"
                for x in routes(self.sheets[6])["options"]
            )
        )
