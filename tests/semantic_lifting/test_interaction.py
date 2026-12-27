"""Offline review of the public proof chain, independent of the private source."""

import json
from pathlib import Path
import pytest
from semantic_lifting import interaction as i
from semantic_lifting.reviewed import Review
from evals.semantic_lifting.srd_effects.composition.interaction import (
    wards,
    detection,
    illusions,
)

HERE = Path(wards.__file__).parent
PHASES = [wards, detection, illusions]


def read(folder, name):
    return json.loads((folder / (name + ".json")).read_bytes())


def test_verified_programs_and_denominators():
    prev = read(HERE.parent / "linked", "growth-receipt")
    for mod in PHASES:
        stage = mod.__name__.split(".")[-1]
        frozen = read(HERE, stage + "-plan")["freeze"]
        arms = [
            (stage, mod.controls()),
            (stage + "-transfer", mod.candidates()),
        ]
        if mod is illusions:
            arms.append(("convergence", illusions.convergence()))
        for name, examples in arms:
            arm = read(HERE, name + "-receipt")
            after = read(HERE, name + "-plan")["freeze"]
            assert {
                k for k in frozen.keys() | after.keys() if frozen.get(k) != after.get(k)
            } <= {"base", "base.gold", "base.compiled"}
            assert prev["qualified"].items() <= arm["qualified"].items()
            assert prev["held"].keys() == arm["held"].keys() | set(arm["new"])
            assert arm["roots"] == arm["records"] + len(arm["held"]) + 1 == 339
            assert arm["attempted"] == (
                len(prev["held"]) if name != stage else len(examples)
            )
            assert set(arm["new"]) == examples.keys()
            for key, cases in examples.items():
                proof = arm["qualified"][key]
                assert proof["accepted"] == sum("expect" in c for c in cases)
                assert proof["refused"] >= 5
                assert (
                    proof["accepted"] + proof["refused"]
                    == proof["relabeled"]
                    == len(cases)
                )
            prev = arm
    assert len(prev["held"]) == 221
    assert prev["new"] == ["spell_arcanists_magic_aura"]
    assert prev["attempted"] == 222
    assert prev["qualified"][prev["new"][0]]["accepted"] == 7
    assert prev["qualified"][prev["new"][0]]["refused"] == 9


def test_observations_are_not_instructions():
    assert i.extent({"range": "120 feet"}) == 120
    for bad in ("0 feet", "-1 feet", "200 yards"):
        with pytest.raises(Review):
            i.extent({"range": bad})
    rule = dict(channels=["casting"], scope="enter")
    for extra in (
        dict(channels=["unknown"]),
        dict(scope="both"),
        dict(execute=True),
        dict(limit="level"),
        dict(except_original=True),
    ):
        with pytest.raises(Review):
            i.exclusions(dict(exclusions=[rule | extra]), 1)


def test_information_disclosure_is_bounded():
    arm = read(HERE, "detection-transfer-receipt")
    assert arm["held"]["spell_locate_creature"] == "unresolved familiarity"
    for group in [detection.controls(), detection.candidates()]:
        for cases in group.values():
            for c in cases:
                for path, v in c.get("expect", {}).items():
                    if path.endswith(".answer"):
                        assert "withheld" not in str(v)
                        assert "private" not in str(v)
    p = detection.controls()["spell_detect_magic"][0]["expect"]
    assert p["result.trace.0.answer"] == {"presence": True}
    assert p["result.trace.1.answer"] == [
        {"aura": "a", "school": "Illusion"},
        {"aura": "b"},
    ]


def test_study_is_scoped_to_observer_and_source():
    seq = illusions.controls()["spell_silent_image"][0]
    assert seq["events"][2]["actor"] == seq["events"][3]["actor"]
    assert seq["events"][3]["actor"] != seq["events"][4]["actor"]
    assert seq["expect"]["result.trace.3"] == {"view": "stone", "through": True}
    assert seq["expect"]["result.trace.4"] == {"view": "door"}
    assert read(HERE, "illusions-transfer-receipt")["held"][
        "spell_arcanists_magic_aura"
    ].startswith("unsupported")
