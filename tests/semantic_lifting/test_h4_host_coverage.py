"""The installed host is a narrower boundary than Gold construction."""

from collections import Counter
import csv
import json
import unittest
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


class Evidence(unittest.TestCase):
    def test_runtime_evidence(self):
        base = c.HERE.parent / "foundations/host_coverage"
        actual = json.loads(
            c.verified(
                base / "actual.json",
                "a1a00f8d3efa3043480d61f4fd217760f81d679a74994b191ee97da566feabe5",
            )
        )
        with c.CATALOG.open() as file:
            spells = {r["id"]: r for r in csv.DictReader(file) if r["kind"] == "spell"}
        offers = actual["offers"]
        self.assertEqual(actual["tests"], 249)
        self.assertEqual(len(spells), 339)
        self.assertEqual(len(offers), 45)
        for k in ("commits", "sources", "proposals"):
            self.assertEqual(offers.keys(), actual[k].keys())
            self.assertTrue(all(actual[k].values()))
        self.assertEqual(sum(map(len, actual["sources"].values())), 54)
        self.assertEqual(len(set(actual["funding"]) & spells.keys()), 9)
        self.assertEqual(len(set(actual["funding"]) & offers.keys()), 4)
        self.assertEqual(
            Counter(v["status"] for k, v in spells.items() if k not in offers),
            {"constructed": 120, "partial": 2, "held": 172},
        )
        counts = Counter()
        for k, v in offers.items():
            self.assertEqual(v["name"], spells[k]["name"])
            self.assertEqual(spells[k]["status"], "constructed")
            self.assertTrue(
                set(actual["sources"][k]) <= {row[1] for row in v["checks"]}
            )
            for route, source, reason in v["checks"]:
                counts[reason] += 1
                if reason != "qualified":
                    self.assertEqual(route, "embedded")
                    self.assertIn(source, actual["sources"][k])
        self.assertEqual(counts, {"qualified": 99, "inspection": 3, "source": 3})
        self.assertEqual(
            sum(
                any(s.startswith("replay/") for s in v)
                for v in actual["commits"].values()
            ),
            4,
        )
