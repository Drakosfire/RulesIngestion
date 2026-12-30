import json
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


def test_joint_program_population():
    d = c.HERE.parent / "foundations/graph_composition"
    result = json.loads(
        c.verified(
            d / "summary.json",
            "6bc86b4ba15be148a65b990da69212b61f78e88b82c9ca241a9535b5d2138438",
        )
    )
    assert result["stats"] == dict(
        stages=7,
        actors=12,
        spells=165,
        actions=8,
        negative=37,
        roots=12,
        forms=24,
        sources=8,
        payments=18,
    )
    assert result["providers_removed"] == 17
    assert len(result["stages"]) == 7 and set(result["stages"].values()) == {174}
    assert len(result["proof_changes"]) == 13
    assert len(result["programs"]) == 174
    assert len(result["partial"]) == 6
    rows = c.read(c.CATALOG, "id")
    linked = result["distinct_receipts"]
    assert set(linked) == {
        "ability_phb24_commander_strike",
        "action_statblock_commander_strike",
        "action_attack",
    }
    assert set(result["partial"]) == {
        k for k in result["programs"] if rows[k]["status"] == "partial"
    }
    assert {
        k for k, v in result["programs"].items() if rows[k]["program_sha256"] != v
    } == set(linked)
    assert all(len(v) == 64 for v in result["programs"].values())
    assert sum(rows[k]["kind"] == "spell" for k in result["programs"]) == 166
