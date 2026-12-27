import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.subscriptions import dice


def test_native_dice_aliases_and_remaining_obligations():
    fields = dict(
        base_d8=2,
        base_slot=1,
        type="Radiant",
        damage_type="Radiant",
        extra_d8_per_slot=1,
        additional_d8_per_slot=1,
        light=True,
    )
    assert dice(fields, 1) == dict(
        kind="Radiant", count=2, sides=8, growth=dict(base=1, basis="slot", increment=1)
    )
    assert fields == {"light": True}
    with pytest.raises(Review):
        dice(dict(base_d8=1, type="Force", damage_type="Fire"), 1)
    with pytest.raises(Review):
        dice(dict(extra_dice="1d4", base_slot=3, extra_d4_per_slot=2, type="Fire"), 1)


def test_registered_hit_oracles():
    from pathlib import Path
    import json
    from evals.semantic_lifting.srd_effects.composition.linked import hit

    root = Path(hit.__file__).parent

    def load(name):
        return json.loads((root / name).read_bytes())

    for name, v in load("hit-plan.json")["freeze"].items():
        if not name.startswith("base"):
            assert load("hit-transfer-plan.json")["freeze"][name] == v
    receipt = load("hit-transfer-receipt.json")
    assert set(receipt["new"]) == hit.candidates().keys()
    assert len(receipt["held"]) == 41
    assert set(receipt["qualified"]) == hit.candidates().keys() | hit.controls().keys()
    for k, cases in (hit.controls() | hit.candidates()).items():
        proof = receipt["qualified"][k]
        assert proof["relabeled"] == len(cases)
        assert proof["accepted"] == sum("expect" in c for c in cases)


def test_action_grant_rejects_incomplete_owners():
    from semantic_lifting.granted import project

    with pytest.raises(Review, match="grant lifetime"):
        project(None, {}, {}, {}, {})
    with pytest.raises(Review, match="grant operation"):
        project(
            None,
            {"duration": {"rounds": 10}, "concentration": True},
            {"range": "60 feet", "components": "V"},
            {},
            {},
        )


def test_frozen_grant_transfer():
    from pathlib import Path
    import json
    from evals.semantic_lifting.srd_effects.composition.linked import grant

    def load(name):
        return json.loads(Path(grant.__file__).with_name(name).read_bytes())

    for k, v in load("grant-plan.json")["freeze"].items():
        if not k.startswith("base"):
            assert load("grant-transfer-plan.json")["freeze"][k] == v
    receipt = load("grant-transfer-receipt.json")
    assert set(receipt["new"]) == {
        "spell_spiritual_weapon",
        "spell_hex",
        "spell_hunters_mark",
    }
    assert receipt["held"]["spell_arcane_sword"] == "invalid quantity"
    assert len(receipt["held"]) == 107
    assert {
        "spell_" + key
        for key in "eyebite sunbeam produce_flame moonbeam heat_metal flame_blade".split()
    } <= receipt["held"].keys()
    for key, cases in (grant.controls() | grant.candidates()).items():
        if key in receipt["qualified"]:
            proof = receipt["qualified"][key]
            assert proof["accepted"] == sum("expect" in c for c in cases)
            assert proof["relabeled"] == len(cases)


def test_price_has_its_own_units_and_policy():
    from semantic_lifting.illumination import price

    class Rules:
        def concept(self, owner, role):
            assert role == "price_policy"
            return owner

        def mechanics(self, owner):
            return {"consumed_only_if_description_says": owner == "evidence"}

    assert price(Rules(), "evidence", 250) == 250
    for value in (0, True, -1, "250"):
        with pytest.raises(Review):
            price(Rules(), "evidence", value)
    with pytest.raises(Review):
        price(Rules(), "unknown", 50)


def test_light_transfer_includes_intersection_cases():
    from pathlib import Path
    import json
    from evals.semantic_lifting.srd_effects.composition.linked import light

    def load(name):
        return json.loads(Path(light.__file__).with_name(name).read_bytes())

    pins = load("light-plan.json")["freeze"]
    assert all(
        load("light-transfer-plan.json")["freeze"][k] == v
        for k, v in pins.items()
        if not k.startswith("base")
    )
    arm = load("light-transfer-receipt.json")
    assert len(arm["held"]) == 43 and len(arm["new"]) == 4
    assert {
        "spell_" + s
        for s in "shining_smite starry_wisp fire_shield dancing_lights moonbeam sunbeam flame_blade".split()
    } <= arm["held"].keys()
    for k, cases in (light.controls() | light.candidates()).items():
        if k in arm["qualified"]:
            assert arm["qualified"][k]["relabeled"] == len(cases)


def test_final_convergence_covers_every_unresolved_identity():
    from pathlib import Path
    import json
    from evals.semantic_lifting.srd_effects.composition.linked import hit

    def read(name):
        return json.loads(Path(hit.__file__).with_name(name + ".json").read_bytes())

    first = read("light-convergence-transfer-receipt")
    last = read("growth-receipt")
    assert len(first["held"]) == 241
    assert first["new"] == ["spell_arcane_sword"]
    assert last["new"] == ["spell_shining_smite"]
    assert last["aliases"] == {
        "spell_shining_smite": {"extra_radiant_d6_per_slot": "extra_d6_per_slot"}
    }
    assert len(last["held"]) == 240
    assert (
        first["held"].keys()
        == last["routes"].keys()
        == last["held"].keys() | set(last["new"])
    )
    assert all(set(x) == {"hit", "grant", "light"} for x in last["routes"].values())
    assert len(last["qualified"]) == 17
    for k, v in read("light-plan")["freeze"].items():
        if not k.startswith("base"):
            assert read("growth-plan")["freeze"][k] == v
    assert first["qualified"].items() <= last["qualified"].items()
