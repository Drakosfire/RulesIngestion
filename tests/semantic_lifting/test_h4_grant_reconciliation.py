"""Pin the negative control independently of the current reader."""

import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_join_boundary():
    base = c.HERE.parent / "foundations/grant_reconciliation"
    result = json.loads(
        c.verified(
            base / "comparison.json",
            "8174bc5c34d0ee830d8f13cdfb0ea31aa13deb393931d2ee4fd46da736914754",
        )
    )
    assert result["releasable"] is False
    rows = c.read(c.CATALOG, "id")
    lost = set(result["previous"]["missing"])
    assert len(lost) == 15 and all(rows[k]["kind"] == "spell" for k in lost)
    assert result["joint"]["missing"] == result["previous"]["missing"]
    assert result["joint_delta"] == dict(
        missing=["action_attack"], extra=[], changed=[]
    )
    assert result["parent"] == dict(programs=174, missing=[])
    assert result["changed_bodies"] == ["spell_color_spray"]
    assert result["stats"] == dict(
        roots=12, forms=24, sources=8, payments=18, actors=12, negative=37
    )
    assert result["menu_changed"] == result["funding_program"] == ["proof"]
    assert result["expected_funding"] != result["funding"]
