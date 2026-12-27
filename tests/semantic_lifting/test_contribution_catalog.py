from collections import Counter
import json

import pytest
from evals.semantic_lifting.srd_effects.composition.contributions.catalog import (
    HERE,
    catalog,
)
from evals.semantic_lifting.srd_effects.composition.held.catalog import table


def test_cohorts_count_spells_once_and_retain_remaining_obligations():
    prior = table("transfer.csv")
    current = table("contributions.csv")
    assert prior.keys() == current.keys() and len(current) == 339
    assert Counter(r["cohort"] for r in current.values()) == {
        "protected": 55,
        "development": 8,
        "transfer": 2,
        "held": 272,
        "partial": 2,
    }
    for k, row in current.items():
        before = prior[k]
        assert row["name"] == before["name"]
        if before["status"] != "held":
            for field in ("status", "program_sha256", "trace_sha256", "remaining"):
                assert row[field] == before[field]
        elif row["status"] == "held":
            assert before["remaining"] == row["remaining"] and row["remaining"]
            assert (
                json.loads(row["all_stops"])["semantic_lifting." + row["reader"]]
                == row["stop"]
            )
        else:
            assert row["reviewed_obligation"] == before["remaining"]
            assert row["status"] == "constructed" and not row["remaining"]
            assert len(row["program_sha256"]) == len(row["trace_sha256"]) == 64
            assert int(row["settled"]) >= 2 and int(row["refused"]) > 5


def test_frozen_inputs_and_cases():
    before = json.loads((HERE / "proof.json").read_bytes())["freeze"]
    after = json.loads((HERE / "transfer.json").read_bytes())["freeze"]
    assert before.items() <= after.items()
    assert after.keys() - before.keys() == {"final17", "withheld.json"}
    rows = table("contributions.csv")
    for name, cohort in [("examples", "development"), ("withheld", "transfer")]:
        tests = json.loads((HERE / (name + ".json")).read_bytes())
        assert set(tests) == {k for k, r in rows.items() if r["cohort"] == cohort}
        for k, case in tests.items():
            accepted = sum("expect" in s for s in case["scenarios"])
            assert int(rows[k]["settled"]) == accepted
            assert int(rows[k]["refused"]) == len(case["scenarios"]) + 5 - accepted


def test_does_not_publish_unverified_results(tmp_path):
    report = tmp_path / "bad"
    report.write_text("{}")
    with pytest.raises(ValueError, match="unexpected input"):
        list(catalog(report))
