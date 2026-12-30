"""Separate provider observations from admission and from Gold parity."""

import unittest
import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


class Providers(unittest.TestCase):
    def test_claims(self):
        base = c.HERE.parent / "foundations/action_host"
        proof = json.loads(
            c.verified(
                base / "summary.json",
                "170311f82e9d634d3e01c81790ffd17a3a88c25fd1f246f798c215b739d9a5ff",
            )
        )
        actual = json.loads(c.verified(base / "actual.json", proof["observations"]))
        self.assertEqual(actual["tests"], 71)
        self.assertEqual(
            proof["comparison"],
            dict(
                alternatives=18,
                authorizations=0,
                identical=False,
                installed=8,
                ordinary=False,
                rebuilt=0,
            ),
        )
        rows = c.read(c.CATALOG, "id")
        covered = proof["reconciliation"]
        self.assertEqual(len(covered), 27)
        self.assertEqual(
            set(covered),
            {
                k
                for k, v in rows.items()
                if v["kind"] not in {"spell", "weapon", "gear"}
                and (
                    v["status"] in {"constructed", "partial"}
                    or v["reader"] == "funding"
                )
            },
        )
        self.assertEqual(
            {k for k, v in covered.items() if not v["observed"]},
            {
                "magic_action",
                "ability_phb24_guided_strike_self",
                "monk_patient_defense_free",
            },
        )
        forms = set(proof["incidental"])
        for k, v in covered.items():
            self.assertTrue(set(v["observed"]) <= set(v["members"]))
            if rows[k]["reader"] == "standard":
                self.assertTrue(forms.isdisjoint(v["members"]))
                forms.update(v["members"])
                self.assertEqual(
                    set(v["observed"]),
                    set(v["members"]) & actual["observations"]["forms"].keys(),
                )
        self.assertEqual(len(forms), 24)
        self.assertEqual(len(actual["observations"]["forms"]), 18)
        self.assertEqual(
            set(actual["installed"]["funding"]),
            actual["observations"]["payment"].keys(),
        )
