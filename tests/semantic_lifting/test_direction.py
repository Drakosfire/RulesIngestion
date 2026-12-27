"""Check reviewed fingerprints and role validation without private source material."""

from pathlib import Path
import json
import pytest
from semantic_lifting.reviewed import Review, digest
from semantic_lifting.offers import weapon, turn_rider
from evals.semantic_lifting.srd_effects.composition.direction import cases

HERE = Path(cases.__file__).parent


def load(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def test_owner_comparisons():
    a = load("control-receipt")
    b = load("transfer-receipt")
    assert (
        a["baseline"]
        == b["baseline"]
        == digest((HERE.parent / "context" / "integration-receipt.json").read_bytes())
    )
    assert a["proofs"].items() <= b["proofs"].items()
    first, second = [
        load(stage + "-plan")["freeze"] for stage in ["control", "transfer"]
    ]
    assert {
        k for k in first.keys() | second.keys() if first.get(k) != second.get(k)
    } == {"previous", "previous.gold", "previous.compiled"}
    assert second["previous"] == digest((HERE / "control-receipt.json").read_bytes())
    assert set(b["proofs"]) == {a["new"], b["new"]}
    assert len({v["name"] for v in b["proofs"].values()}) == 1
    for field in ("program", "trace"):
        assert len({v[field] for v in b["proofs"].values()}) == 2
    edges = 0
    for name in ("control", "transfer"):
        data = load(name)
        report = load(name + "-receipt")
        edges += len(data["links"]) + len(data["rules"])
        assert report["deletions"] == edges
        assert data["id"] == report["new"]
        assert first["offer-" + name + ".json"] == digest(
            (HERE / (name + ".json")).read_bytes()
        )
        row = report["proofs"][data["id"]]
        assert row["settled"] >= 10 and row["refused"] >= 12
    for p in HERE.glob("*.py"):
        assert first["offer-" + p.name] == digest(p.read_bytes())


def test_equipment_requires_consistent_delivery():
    entry = dict(
        damage="2d4 Bludgeoning",
        category="Simple Melee Weapons",
        properties="Light, Thrown (Range 15/45)",
    )
    assert weapon(entry)["dice"] == 2 and weapon(entry)["long"] == 45
    for patch in (
        dict(properties="Heavy"),
        dict(properties="Thrown (Range 60/5)"),
        dict(damage="3d0 Slashing"),
    ):
        with pytest.raises(Review):
            weapon(entry | patch)


def test_no_unverified_progression():
    with pytest.raises(Review):
        turn_rider(
            dict(mechanics=dict(dice_column="Extra")),
            dict(columns=["Level", "Extra"], rows=[["1", "1d6"], ["1", "3d6"]]),
        )
