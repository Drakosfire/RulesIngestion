import json
import os
from pathlib import Path
import pytest
from scripts.common_study import DIRECTORY


def test_final_gate_requires_complete_input_freeze(monkeypatch):
    root = os.getenv("DUNGEON_RESEARCH_ROOT")
    if not root:
        pytest.skip("needs shared preflight")
    monkeypatch.syspath_prepend(root)
    from Research.preflight import gate

    plan = json.loads((DIRECTORY / "h4-common-rebuild.json").read_bytes())
    record = gate.load(Path(root) / "Research/preflight/catalog.json")[
        "h4-common-rebuild"
    ]
    pins = plan["freeze"]
    actual = {"projection": pins["implementation"]}
    gate.validate(record, plan, actual, pins)
    for field in (
        "providers",
        "programs",
        "reference",
        "probe",
        "worker",
        "engine",
        "revision",
        "catalog",
        "fixtures",
    ):
        with pytest.raises(ValueError, match="Frozen"):
            gate.validate(record, plan, actual, dict(pins, **{field: "changed"}))
    with pytest.raises(ValueError):
        gate.verify_measurements(gate.requirements(record, actual), {"settled": 55})
