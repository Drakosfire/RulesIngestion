from collections import Counter
import json
import pytest
from evals.semantic_lifting.srd_effects.composition.areas.catalog import HERE, render
from evals.semantic_lifting.srd_effects.composition.held.catalog import table
from semantic_lifting.reviewed import Review, digest


def test_all_holds_retain_obligations_and_old_proofs():
    rows = table("areas.csv")
    old = table("contributions.csv")
    assert len(rows) == 339 and rows.keys() == old.keys()
    assert Counter(x["status"] for x in rows.values()) == dict(
        constructed=75, held=262, partial=2
    )
    for key, row in rows.items():
        prior = old[key]
        assert row["previous_stop"] == prior["stop"]
        if prior["status"] != "held":
            assert all(
                row[f] == prior[f]
                for f in ("status", "program_sha256", "trace_sha256", "remaining")
            )
        elif row["status"] == "held":
            assert row["remaining"] and row["remaining"] == prior["remaining"]
            assert (
                json.loads(row["all_stops"])["semantic_lifting." + row["reader"]]
                == row["stop"]
            )
        else:
            assert prior["remaining"] == row["reviewed_obligation"]
            assert (
                row["casting_modes"]
                and not row["remaining"]
                and len(row["trace_sha256"]) == 64
            )


def test_eligibility_does_not_count_as_execution():
    rows = table("areas.csv").values()
    assert sum(bool(r["casting_modes"]) for r in rows) == 332
    group = [r for r in rows if r["previous_stop"] == "trigger terms"]
    assert len(group) == 81 and sum(bool(r["casting_modes"]) for r in group) == 78
    assert Counter(r["status"] for r in group) == dict(held=80, constructed=1)
    assert (
        sum(
            r["previous_stop"] == "unknown consequence" and r["status"] == "constructed"
            for r in rows
        )
        == 9
    )


def test_no_consumer_change_during_transfer():
    proof = json.loads((HERE / "proof.json").read_bytes())["freeze"]
    transfer = json.loads((HERE / "transfer.json").read_bytes())["freeze"]
    assert proof.items() <= transfer.items()
    assert transfer.keys() - proof.keys() == {
        "proof17",
        "additional.json",
        "held-fields.json",
    }
    for name in (
        "study.py",
        "behavior.py",
        "development.json",
        "examples.json",
        "held-fields.json",
        "additional.json",
    ):
        assert transfer[name] == digest((HERE / name).read_bytes())
    rows = table("areas.csv")
    for name, group in [
        ("examples.json", "development"),
        ("additional.json", "transfer"),
    ]:
        cases = json.loads((HERE / name).read_bytes())
        cases = cases.get("areas", cases)
        assert cases.keys() == {k for k, row in rows.items() if row["cohort"] == group}
        for k, scenarios in cases.items():
            row = rows[k]
            assert (
                int(row["settled"]) + int(row["refused"]) + int(row["other_states"])
                == len(scenarios) + 4
            )


def test_refuse_unverified_report(tmp_path):
    p = tmp_path / "candidate"
    p.write_text("{}")
    with pytest.raises(Review):
        render(p, p)
