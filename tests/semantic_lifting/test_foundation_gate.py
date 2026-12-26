import json

import pytest
from scripts import foundation_study as study


def test_preflight_rejects_changed_runtime(tmp_path, monkeypatch):
    import os
    import sys

    if "DUNGEON_RESEARCH_ROOT" not in os.environ:
        pytest.skip("research catalog checkout required")
    manifest = json.loads((study.HERE / "plan.json").read_text())
    paths = tmp_path / "tests/fixtures/vnext"
    paths.mkdir(parents=True)
    (paths / "buddy_shaped_admission_v1.json").write_text("{}")
    altered = tmp_path / "altered"
    altered.write_bytes(b"untrusted")
    monkeypatch.setenv("DM_SOURCE", str(tmp_path))
    monkeypatch.setenv("COMPOSE_BIN", str(altered))
    monkeypatch.setattr(sys, "argv", ["study", str(altered), str(altered)])
    assert "runtime" in manifest["freeze"]
    with pytest.raises(ValueError, match="Frozen"):
        study.main()
