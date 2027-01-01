"""Guard the offline registration even on machines without the private inputs."""

import json
import os
from pathlib import Path

import pytest


def test_registered_bond_replay_refuses_changed_runtime(monkeypatch):
    root = os.getenv("DUNGEON_RESEARCH_ROOT")
    if not root:
        pytest.skip("needs shared preflight")
    monkeypatch.syspath_prepend(root)
    from Research.preflight import gate

    path = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_bond_replay/plan.json"
    )
    plan = json.loads(path.read_text())
    record = gate.load(Path(root) / "Research/preflight/catalog.json")[
        "h5-rank-bond-replay"
    ]
    pinned = plan["freeze"]
    actual = dict(observation="replay")
    gate.validate(record, plan, actual, pinned)
    with pytest.raises(ValueError, match="Frozen"):
        gate.validate(record, plan, actual, dict(pinned, storage="changed"))
