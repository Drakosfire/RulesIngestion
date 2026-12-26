"""Guard the offline registration even on machines without the private inputs."""

import json
import os
from pathlib import Path

import pytest


def test_registered_save_grant_refuses_changed_runtime(monkeypatch):
    root = os.getenv("DUNGEON_RESEARCH_ROOT")
    if not root:
        pytest.skip("needs shared preflight")
    monkeypatch.syspath_prepend(root)
    from Research.preflight import gate

    path = Path(
        "evals/semantic_lifting/srd_effects/composition/foundation/save_grants.json"
    )
    plan = json.loads(path.read_text())
    record = gate.load(Path(root) / "Research/preflight/catalog.json")[
        "srd-save-grants"
    ]
    pinned = plan["freeze"]
    actual = dict(bindings=pinned["delta"])
    gate.validate(record, plan, actual, pinned)
    with pytest.raises(ValueError, match="Frozen"):
        gate.validate(record, plan, actual, dict(pinned, runtime="changed"))
    with pytest.raises(ValueError):
        gate.verify_measurements(gate.requirements(record, actual), dict(controls=6))
