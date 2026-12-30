from pathlib import Path
import json
import pytest
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review
from semantic_lifting.rank_allowances import allowances
from evals.semantic_lifting.srd_effects.composition.foundations.rank_allowances.link import (
    attach,
)


def fixture():
    g = Slice({"ranks": {"rank_policy": {"branches": True}}}, [], {})
    tracks = {}
    roles = {}
    for track, level in [("crew", 1), ("pilot", 2)]:
        key = track + "_stock"
        table = track + "_ranks"
        tracks[track] = dict(
            table=table,
            rows=[{"Fuel": None if i < level else str(i + 1)} for i in (1, 2)],
        )
        g.nodes[table] = dict(progression_witness={"index": table})
        g.nodes[key] = dict(
            class_level=level, mechanics=dict(tank=dict(limit="Fuel", table=table))
        )
        g.edges.extend(
            [
                dict(subject=track, predicate="uses_progression", object=table),
                dict(
                    subject=key,
                    predicate="feature_evidence_for",
                    object=track,
                    rank=level,
                    anchor=key,
                ),
                dict(subject=key, predicate="evidence_for", object=track),
            ]
        )
        roles[key] = ["tank", "limit"]
    attach(g, roles, tracks)
    return g, tracks


def test_same_heading_independent_owners():
    g, t = fixture()
    assert allowances(g, "ranks", t, g.nodes.__getitem__) == {
        "crew_stock": dict(owner="crew", rank=1, column="Fuel"),
        "pilot_stock": dict(owner="pilot", rank=2, column="Fuel"),
    }
    g.edges.pop()
    with pytest.raises(Review):
        allowances(g, "ranks", t, g.nodes.__getitem__)


@pytest.mark.parametrize("value", [None, "-", "0", "02", 2, True, "1d8", "65536"])
def test_unavailable_or_invalid_after_award(value):
    g, t = fixture()
    t["pilot"]["rows"][1]["Fuel"] = value
    with pytest.raises(Review):
        allowances(g, "ranks", t, g.nodes.__getitem__)


def test_early_cell_and_wrong_track():
    g, t = fixture()
    t["pilot"]["rows"][0]["Fuel"] = "1"
    with pytest.raises(Review):
        allowances(g, "ranks", t, g.nodes.__getitem__)
    g, t = fixture()
    g.nodes["crew_stock"]["mechanics"]["tank"]["table"] = "pilot_ranks"
    with pytest.raises(Review):
        allowances(g, "ranks", t, g.nodes.__getitem__)


def test_replay():
    folder = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_allowances"
    )
    result = json.loads((folder / "summary.json").read_bytes())
    assert (
        result["previous"]
        == json.loads((folder / "plan.json").read_bytes())["freeze"]["gold"]
    )
    assert result["stats"] == dict(
        absent=6,
        actions=174,
        cells=160,
        columns=8,
        controls=2,
        overlaps=272,
        paired=25080,
        prior=1,
        refused=8,
        single=240,
        transfer=6,
    )
