import json
import os
from pathlib import Path

import pytest

from scripts import reaction_eligibility as runner


@pytest.mark.skipif(
    not os.getenv("DUNGEON_RESEARCH_ROOT"), reason="shared gate required"
)
def test_drift_before_projection(monkeypatch, tmp_path):
    archive = tmp_path / "changed"
    archive.write_bytes(b"changed")
    monkeypatch.setenv("OM", os.environ["DUNGEON_RESEARCH_ROOT"])
    monkeypatch.setattr(
        runner.sys, "argv", ["probe", str(archive), str(tmp_path / "out")]
    )
    monkeypatch.setattr(
        runner, "paired", lambda *_: pytest.fail("ran before admission")
    )
    with pytest.raises(ValueError, match="Frozen"):
        runner.main()


def test_no_blind_promotion():
    plan = json.loads((Path(runner.DATA) / "plan.json").read_text())
    assert plan["inherit"] == ["selection"]
    assert set(plan["changes"]) == {"graph"}
