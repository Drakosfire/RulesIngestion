from copy import deepcopy
import pytest
from semantic_lifting.srd_program import Slice, Review
from evals.semantic_lifting.srd_effects.composition.clouds.graph import attach


def sample():
    nodes = {
        "a": {},
        "m": dict(
            semantics={},
            mechanics=dict(
                event="caster_turn_start", direction="away_from_caster", feet=15
            ),
        ),
        "d": dict(
            semantics={},
            mechanics=dict(events=["area_enters_space"], moving_cloud=True),
        ),
        "spell_range_movable": {},
    }
    links = [dict(subject="a", predicate="uses_concept", object=o) for o in ("m", "d")]
    links.extend(dict(subject=k, predicate="supported_by", object="e") for k in nodes)
    return Slice(nodes, links, {"e": {}})


def test_motion_qualification():
    g = sample()
    for broken in ("links", "evidence", "unknown", "crossing"):
        bad = deepcopy(g)
        if broken == "links":
            bad.edges.pop(0)
        if broken == "evidence":
            bad.evidence.clear()
        if broken == "unknown":
            bad.nodes["m"]["mechanics"]["extra"] = True
        if broken == "crossing":
            bad.nodes["d"]["mechanics"]["events"] = ["enters"]
        with pytest.raises(Review):
            attach(bad, "a", "m", "d")
    attach(g, "a", "m", "d")
    assert g.concept("a", "motion_provider") == g.concept("d", "crossing_source") == "m"
    assert g.concept("m", "range_policy") == "spell_range_movable"
    assert g.nodes["m"]["mechanics"]["feet"] == 15
    assert g.nodes["m"]["mechanics"]["choice"] is False


def test_motion_is_a_source_instruction():
    from semantic_lifting.areas import movement
    from semantic_lifting.damage import Damage
    from semantic_lifting.exposures import schedule

    g = sample()
    attach(g, "a", "m", "d")
    g.nodes["spell_range_movable"]["mechanics"] = dict(
        description_can_override=True, later_range_restricted_by_default=False
    )
    r = Damage(g, {})
    m = g.nodes["m"]["mechanics"]
    assert movement(r, "m", m) == dict(
        when="caster_turn_start",
        feet=15,
        direction="away_from_caster",
        choice=False,
        range_at_placement_only=True,
    )
    for change in (
        dict(event="own_turn_end"),
        dict(direction="toward"),
        dict(feet=True),
        dict(choice=1),
        dict(other=True),
    ):
        with pytest.raises(Review):
            movement(r, "m", m | change)
    g.nodes["spell_range_movable"]["mechanics"]["later_range_restricted_by_default"] = (
        True
    )
    with pytest.raises(Review):
        movement(r, "m", m)
    assert schedule(
        dict(
            events=[
                "area_enters_space",
                "enters",
                "appears_around",
                "ends_own_turn_inside",
            ],
            maximum_saves_per_turn=1,
        )
    ) == dict(when=["crossing", "end", "entry", "initial"], once=True)


def test_motion_control_matches_public_cases():
    import json
    from hashlib import sha256
    from evals.semantic_lifting.srd_effects.composition.clouds.cases import suite
    from evals.semantic_lifting.srd_effects.composition.area_composition.transfer import (
        graph,
    )

    folder = graph.HERE.parents[1] / "clouds"

    def read(name):
        return json.loads((folder / name).read_bytes())

    pins = read("control-plan.json")["freeze"]
    for field, name in dict(
        cloud_control="control.json",
        projection="graph.py",
        evaluator="study.py",
        cloud_cases="cases.py",
        expectations="observations.json",
    ).items():
        assert sha256((folder / name).read_bytes()).hexdigest() == pins[field]
    key = read("control.json")["root"]
    original = json.loads((graph.HERE / "cases.json").read_bytes())
    receipt = read("control-receipt.json")
    assert (receipt["roots"], receipt["records"], receipt["prior"]) == (
        339,
        80,
        dict(cases=195, mutations=221),
    )
    assert set(receipt["new"]) == {key}
    for name, facts in read("observations.json").items():
        fixture = suite(facts, original[name])
        assert len(fixture["cases"]) == receipt["new"][key]["relabeled"] == 59
        assert (
            sum("expect" in case for case in fixture["cases"])
            == receipt["new"][key]["accepted"]
            == 20
        )
        assert fixture["bindings"]["POOL"]["when"] == [
            "crossing",
            "end",
            "entry",
            "initial",
        ]


def test_cloudkill_uses_frozen_consumers_and_preserves_control():
    import json
    from hashlib import sha256
    from evals.semantic_lifting.srd_effects.composition.clouds import graph

    from pathlib import Path

    folder = Path(graph.__file__).parent

    def read(name):
        return json.loads((folder / name).read_bytes())

    pins = read("control-plan.json")["freeze"]
    transfer = read("transfer-plan.json")["freeze"]
    assert transfer.keys() - pins.keys() == {
        "proposal",
        "control17",
        "control17.gold",
        "control17.compiled",
    }
    assert all(transfer[k] == v for k, v in pins.items())
    for key, name in (
        ("proposal", "transfer.json"),
        ("control17", "control-receipt.json"),
    ):
        assert sha256((folder / name).read_bytes()).hexdigest() == transfer[key]
    control = read("control-receipt.json")
    receipt = read("transfer-receipt.json")
    assert receipt["prior"] == control["prior"]
    assert (receipt["roots"], receipt["records"], receipt["mutations"]) == (339, 81, 57)
    assert receipt["new"].keys() == read("observations.json").keys()
    assert control["new"].items() <= receipt["new"].items()
    proof = receipt["new"][read("transfer.json")["root"]]
    assert (proof["accepted"], proof["refused"], proof["relabeled"]) == (20, 39, 59)
