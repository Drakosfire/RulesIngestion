import json
import os
from hashlib import sha256
from pathlib import Path

import pytest

from evals.semantic_lifting.srd_effects.composition.remaining import compare as study
from semantic_lifting.reviewed import Review


def read(path):
    return json.loads(path.read_bytes())


def test_review_population_and_ownership():
    data = study.records(study.TABLES / "composition.csv")
    review = study.records(study.HERE / "obligations.psv", "|")
    cohort = {r["spell"] for r in data if r["arm"] == "transfer"}
    assert len(cohort) == 36
    group = study.select(data, review, dict(candidates=cohort))
    with pytest.raises(Review):
        study.select(data, review[:-1], dict(candidates=cohort))
    roles = read(study.ROLES)["semantics"]
    additions = read(study.HERE / "additions.json")
    assert {"spell_" + k for k in additions["fields"]} == group
    assert len(additions["joins"]) == 7
    edits = {
        "spell_" + k + "_" + suffix: fields
        for k, row in additions["fields"].items()
        for suffix, fields in row.items()
    }
    assert len(edits) == 36 and sum(map(len, edits.values())) == 100
    assert edits.keys() <= roles.keys()
    assert len(roles) == 55


def test_original_implementation_is_retained():
    plan = read(study.HERE / "plan.json")
    prior = read(study.HERE.parent / "foundation/transfer.json")
    assert prior["freeze"].items() <= plan["freeze"].items()
    assert (
        sha256(Path(study.__file__).read_bytes()).hexdigest()
        == plan["freeze"]["driver"]
    )


def test_gate_fails_closed(monkeypatch):
    if not os.getenv("DUNGEON_RESEARCH_ROOT"):
        pytest.skip("needs the registered research checkout")

    monkeypatch.syspath_prepend(os.environ["DUNGEON_RESEARCH_ROOT"])
    from Research.preflight import gate

    plan = read(study.HERE / "plan.json")
    record = gate.load(gate.ROOT / "catalog.json")["srd-remaining"]
    actual = dict(execution="grants", comparison="three-arms")
    for k in ("implementation", "additions", "driver", "proof", "runtime", "roles"):
        with pytest.raises(ValueError, match="Frozen"):
            gate.validate(record, plan, actual, {**plan["freeze"], k: "substitute"})
    required = gate.requirements(record, actual)
    counts = dict.fromkeys(required, 1)
    gate.verify_measurements(required, dict(counts, transfers=0))
    with pytest.raises(ValueError):
        gate.verify_measurements(required, dict(counts, controls=0))


def test_catalog_join_and_counts():
    from evals.semantic_lifting.srd_effects.composition.remaining import report

    rows = study.records(study.HERE / "catalog.csv")
    assert len(rows) == len({r["spell"] for r in rows}) == 35
    assert report.report(rows) == (study.HERE / "review.md").read_text()
    assert sum(int(r["physical_anchors_joined"]) for r in rows) == 7
    assert sum(len(r["added_fields"].split()) for r in rows) == 100
    assert all(
        r["disposition"] == "held" and all(r[k + "_stop"] for k in "ABC") for r in rows
    )
    assert sum(r["C_stop"] != r["B_stop"] for r in rows) == 13
    assert (
        sum(r["C_stop"].split(":")[0] != r["B_stop"].split(":")[0] for r in rows) == 11
    )
    assert {
        r["spell"] for r in rows if r["C_capacity"].startswith("levels")
    } == study.SCALE
    assert sum(10 - int(r["level"]) for r in rows if r["spell"] in study.SCALE) == 47
    assert sum(r["A_capacity"].startswith("levels") for r in rows) == 1
    refs = study.records(study.TABLES / "sources.csv")
    expected = set()
    for r in rows:
        owners = set(r["owners"].split())
        expected.update(owners)
        assert owners | {r["spell"]} == {
            v["node"] for v in refs if v["spell"] == r["spell"]
        }
    assert len(expected) == 54


def test_refuse_foreign_output(tmp_path):
    from evals.semantic_lifting.srd_effects.composition.remaining import report

    altered = tmp_path / "untrusted"
    altered.write_text("{}")
    with pytest.raises(ValueError, match="changed source"):
        report.render(altered, altered, altered)
