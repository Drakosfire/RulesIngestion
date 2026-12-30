"""Public item receipt checks without the private graph."""

from collections import Counter
import json
import unittest
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


class Equipment(unittest.TestCase):
    def test_mode_coverage(self):
        base = c.HERE.parent / "foundations/equipment_host"
        summary = json.loads(
            c.verified(
                base / "summary.json",
                "7417bc7c95d590f888688cc4088fc2f9cccca9a96999fc932dd143813b00e0ae",
            )
        )
        result = json.loads(c.verified(base / "results.json", summary["results"]))
        catalog = c.read(c.CATALOG, "id")
        gear = {k: v for k, v in catalog.items() if v["kind"] == "gear"}
        weapons = result["weapons"]
        self.assertEqual(
            weapons.keys(), {k for k, v in catalog.items() if v["kind"] == "weapon"}
        )
        self.assertEqual(len(weapons), 38)
        pairs = Counter()
        modes = Counter()
        for key, r in weapons.items():
            self.assertTrue(r["domains"])
            self.assertEqual(r["domains"], sorted(set(r["domains"])))
            self.assertIn(r["projected"], [None, r["property"]])
            pairs[
                r["property"], r["projected"] is not None, catalog[key]["status"]
            ] += 1
            for mode, due in r["modes"].items():
                self.assertEqual(due, int(mode != "melee"))
                modes[mode] += 1
        self.assertEqual(
            pairs,
            {
                ("Vex", True, "constructed"): 8,
                ("Nick", True, "constructed"): 4,
                ("Sap", True, "constructed"): 6,
                ("Slow", False, "constructed"): 7,
                ("Push", False, "constructed"): 4,
                ("Cleave", False, "constructed"): 2,
                ("Topple", False, "partial"): 5,
                ("Graze", False, "partial"): 2,
            },
        )
        self.assertEqual(modes, {"melee": 28, "ranged": 9, "thrown": 7})
        self.assertEqual(
            sum(len(v["domains"]) * len(v["modes"]) * 2 for v in weapons.values()), 380
        )
        self.assertEqual(sum(len(v["domains"]) for v in weapons.values()), 161)
        self.assertEqual(len(gear), 82)
        self.assertEqual(
            set(result["light"]),
            {k for k, v in gear.items() if v["status"] == "partial"},
        )
        self.assertEqual(
            result["restore"].keys(),
            {k for k, v in gear.items() if v["status"] == "constructed"},
        )
        self.assertEqual(sum(sum(p.values()) for p in result["restore"].values()), 8)
