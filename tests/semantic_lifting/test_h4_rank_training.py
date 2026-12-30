import json
from pathlib import Path
import pytest

from semantic_lifting.srd_program import Slice
from semantic_lifting.rank_training import gains, initial_axes
from semantic_lifting.reviewed import Review
from evals.semantic_lifting.srd_effects.composition.foundations.rank_training.oracle import (
    AXES,
    reference,
)


def test_new_track_and_feature():
    labels = {"Steel": "body", "Spirit": "mind"}
    assert initial_axes({"rows": [["Focus", "Spirit and Steel"]]}, "Focus", labels) == [
        "body",
        "mind",
    ]
    rule = dict(class_level=2, mechanics=dict(save_proficiencies=["Steel"]))
    evidence = dict(
        predicate="feature_evidence_for",
        subject="shield",
        object="pilot",
        rank=2,
        anchor="observation",
    )
    graph = Slice({"shield": rule}, [evidence], {})
    tracks = dict(pilot=dict(rows=[{}, {}]))
    assert gains(graph, tracks, labels)["shield"] == dict(
        owner="pilot", rank=2, axes=["body"], anchor="observation"
    )
    rule["mechanics"] = dict(all_save_proficiencies=True)
    assert gains(graph, tracks, labels)["shield"]["axes"] == ["body", "mind"]
    for key, val in [
        ("class_level", True),
        ("class_level", 3),
        ("mechanics", dict(all_save_proficiencies=True, when="dark")),
        ("mechanics", dict(save_proficiencies=["Missing"])),
        ("mechanics", dict(save_proficiencies=["Steel"], all_save_proficiencies=True)),
    ]:
        old = rule[key]
        rule[key] = val
        with pytest.raises(Review):
            gains(graph, tracks, labels)
        rule[key] = old
    graph.edges.append(evidence)
    with pytest.raises(Review):
        gains(graph, tracks, labels)


@pytest.mark.parametrize(
    "rows",
    [
        [],
        [["Focus", "Steel"], ["Focus", "Steel"]],
        [["Focus", "Steel and Steel"]],
        [["Focus", "Fire"]],
    ],
)
def test_unverified_axis(rows):
    with pytest.raises(Review):
        initial_axes({"rows": rows}, "Focus", {"Steel": "body"})


def test_order_and_local_rank():
    prof = {
        "wizard": ["intelligence", "wisdom"],
        "rogue": ["dexterity", "intelligence"],
    }
    fields = dict.fromkeys(AXES, 14)
    rows = [["wizard", 1], ["rogue", 15]]
    a = reference(prof, rows, fields)
    b = reference(prof, rows[::-1], fields)
    assert a["wisdom"] == dict(owners=["rogue", "wizard"], value=7)
    assert b["wisdom"] == dict(owners=["rogue"], value=7)
    assert a["dexterity"]["value"] == 2 and b["dexterity"]["value"] == 7
    assert (
        reference(prof, [["wizard", 2], ["rogue", 14]], fields)["charisma"]["value"]
        == 2
    )


def test_replay():
    folder = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_training"
    )
    proof = json.loads((folder / "summary.json").read_text())
    assert (
        proof["previous"]
        == json.loads((folder / "plan.json").read_text())["freeze"]["gold"]
    )
    assert proof["stats"] == dict(
        actions=174,
        controls=2,
        transfer=10,
        grants=2,
        overlaps=1148,
        paired=25080,
        prior=1,
        refused=9,
        scores=360,
        single=240,
        tracks=12,
    )
