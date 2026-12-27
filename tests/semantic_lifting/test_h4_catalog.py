"""Public checks need no private source or Rust installation."""

from collections import Counter
import csv
import json
import unittest
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


class Catalog(unittest.TestCase):
    def setUp(self):
        self.items = c.read(c.CATALOG, "id")
        self.spells = {k: v for k, v in self.items.items() if v["kind"] == "spell"}
        self.held = {k: v for k, v in self.spells.items() if v["status"] == "held"}

    def test_one_entry_per_identity(self):
        with c.CATALOG.open() as f:
            self.assertEqual(next(csv.reader(f)), c.FIELDS)
        self.assertTrue(
            all(
                set(v) == set(c.FIELDS) and v["source_refs"] and v["name"]
                for v in self.items.values()
            )
        )
        self.assertEqual(
            Counter(v["status"] for v in self.spells.values()),
            dict(constructed=75, partial=2, held=262),
        )
        self.assertEqual(
            {k for k, v in self.spells.items() if v["status"] == "partial"},
            {"spell_sunburst", "spell_hideous_laughter"},
        )
        self.assertIn("mechanics.action", self.spells["spell_divine_smite"]["roles"])
        extras = [v for k, v in self.items.items() if k not in self.spells]
        self.assertTrue(
            all(v["status"] == "unassessed" and not v["program_sha256"] for v in extras)
        )
        self.assertEqual(
            Counter(v["kind"] for v in extras),
            {
                "action": 12,
                "ability": 6,
                "action option": 101,
                "ability evidence": 475,
                "action or trait evidence": 817,
            },
        )
        for key in (
            "fighter_action_surge",
            "action_attack",
            "invocation_agonizing_blast",
            "assassin_cunning_action",
            "aboleth_tentacle",
            "ranger_relentless_hunter",
        ):
            self.assertIn(key, self.items)
        self.assertIn("list_evidence", self.items["wisdom"]["roles"])

    def test_history_and_status(self):
        current, prior, closure, held = c.snapshots()
        self.assertEqual(current.keys(), self.spells.keys())
        self.assertEqual(held, self.held.keys())
        for k, v in self.spells.items():
            for f in (
                "status",
                "program_sha256",
                "trace_sha256",
                "stop",
                "casting_modes",
                "timing_stop",
            ):
                self.assertEqual(current[k][f], v[f], (k, f))
            if k in held:
                self.assertTrue(all(v[f].strip() for f in c.REVIEW))
                self.assertEqual(v["earlier_review"], closure[k]["review"])
                self.assertEqual(v["prior_obligation"], current[k]["remaining"])
                for f in ("entry_stop", "full_stop", "clock_after", "capacity_after"):
                    self.assertEqual(v[f], prior[k][f])
        self.assertEqual(sum(bool(v["casting_modes"]) for v in self.held.values()), 255)

    def test_comparison_scope(self):
        detail = {k for k, v in self.held.items() if v["area_detail"]}
        self.assertEqual(
            detail,
            {
                "spell_" + x
                for x in (
                    "web",
                    "darkness",
                    "wall_of_fire",
                    "wall_of_thorns",
                    "wall_of_ice",
                    "insect_plague",
                )
            },
        )
        self.assertEqual(sum(bool(v["area_binding"]) for v in self.held.values()), 64)
        self.assertEqual(
            sum(
                v["area_binding"] != v["area_detail"]
                for k, v in self.held.items()
                if k in detail
            ),
            3,
        )
        self.assertFalse(
            any(v["area_detail"] and not v["area_binding"] for v in self.items.values())
        )

    def test_reject_drift(self):
        plan = json.loads((c.HERE / "plan.json").read_text())
        self.assertEqual(plan["freeze"]["transfer17.gold"], c.GOLD)
        for name in ["study.py", "claims.json"]:
            c.verified(c.HERE / name, plan["freeze"][name])
        with self.assertRaisesRegex(ValueError, "drift"):
            c.verified(c.CATALOG, c.REPORT)

    def test_active_references(self):
        path = c.ROOT.parents[2] / "Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md"
        body = path.read_text()
        self.assertIn("srd_effects/catalog.csv", body)
        self.assertNotIn("spell_coverage/results/", body)
