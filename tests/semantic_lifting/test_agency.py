"""Published replay chain and exact denominators. No private Gold required."""

import json
from pathlib import Path
import pytest
from semantic_lifting import communication as rules
from semantic_lifting.reviewed import Review
from evals.semantic_lifting.srd_effects.composition.agency import (
    communication,
    movement,
    control,
)

HERE = Path(communication.__file__).parent
PHASES = [communication, movement, control]


def read(stem):
    return json.loads((HERE / (stem + ".json")).read_bytes())


def test_frozen_pairs_and_replay():
    prev = read("../interaction/convergence-receipt")
    for module in PHASES:
        name = module.__name__.split(".")[-1]
        frozen = read(name + "-plan")["freeze"]
        arms = [(name, module.controls()), (name + "-transfer", module.candidates())]
        for stage, suites in arms:
            now = read(stage + "-receipt")
            plan = read(stage + "-plan")
            assert {k for k, v in plan["freeze"].items() if frozen.get(k) != v} <= {
                "base",
                "base.gold",
                "base.compiled",
            }
            assert plan["freeze"].keys() == frozen.keys()
            assert prev["qualified"].items() <= now["qualified"].items()
            assert now["records"] == prev["records"] + len(suites)
            assert set(now["new"]) == suites.keys()
            assert now["roots"] == 339 == len(now["held"]) + now["records"] + 1
            assert prev["held"].keys() == now["held"].keys() | suites.keys()
            assert now["attempted"] == (2 if stage == name else len(prev["held"]))
            assert now["mutations"] >= prev["mutations"]
            for k, tests in suites.items():
                proof = now["qualified"][k]
                assert proof["accepted"] == sum("expect" in t for t in tests) >= 3
                assert (
                    len(tests)
                    == proof["relabeled"]
                    == proof["accepted"] + proof["refused"]
                )
                assert proof["refused"] >= 5
            prev = now


def test_family_disclosures():
    assert len(read("communication-transfer-receipt")["held"]) == 212
    for key, items in communication.candidates().items():
        for case in items:
            assert "never" not in str(case.get("expect"))
    with pytest.raises(Review):
        rules.fixed({"allow_reply": 1}, allow_reply=True)
    with pytest.raises(Review):
        rules.priced(
            {"components": "M (tokens worth 25+ GP)"},
            {"minimum_gp": 25, "consume": True},
        )


def test_movement_replay():
    arm = read("movement-transfer-receipt")
    assert len(arm["held"]) == 199
    assert "spell_maze" in arm["new"]
    assert arm["held"]["spell_blink"].startswith("unsupported")
    assert arm["held"]["spell_teleport"] == "owner inventory"
    changes = movement.controls()["spell_fly"]
    assert any(c.get("expect", {}).get("result.trace.1.falls.a") for c in changes)
    assert any(c.get("expect", {}).get("result.trace.1.left") == 15 for c in changes)


def test_control_revision_only_changes_one_new_trace():
    for label in ("control", "control-transfer"):
        old = read("initial/" + label + "-receipt")
        current = read(label + "-receipt")
        key = "spell_command"
        assert old["qualified"][key]["trace"] != current["qualified"][key]["trace"]
        current["qualified"][key]["trace"] = old["qualified"][key]["trace"]
        assert old == current
    assert len(current["held"]) == 190
    assert current["held"]["spell_irresistible_dance"] == "competing movement"
    assert current["held"]["spell_modify_memory"] == "owner inventory"
    assert current["held"]["spell_planar_binding"].startswith("unsupported")
