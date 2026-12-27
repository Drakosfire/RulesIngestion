"""Receipt checks independent of private Gold and the Rust toolchain."""

import json
from pathlib import Path
import pytest

from evals.semantic_lifting.srd_effects.composition.context import predicates, entities
from semantic_lifting.reviewed import Review
from semantic_lifting import predicates as compiler

HERE = Path(predicates.__file__).parent
PHASES = [predicates, entities]


def load(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def check_cases(suites, proofs):
    for k, cases in suites.items():
        proof = proofs[k]
        assert proof["accepted"] == sum("expect" in c for c in cases) >= 3
        assert proof["refused"] >= 5
        assert proof["relabeled"] == proof["accepted"] + proof["refused"] == len(cases)


def test_frozen_evidence():
    prior = load("../agency/synthesis-receipt")
    for module in PHASES:
        name = module.__name__.split(".")[-1]
        pins = load(name + "-plan")["freeze"]
        for stage, cases in [
            (name, module.controls()),
            (name + "-transfer", module.candidates()),
        ]:
            now = load(stage + "-receipt")
            actual = load(stage + "-plan")["freeze"]
            assert actual.keys() == pins.keys()
            assert {k for k, v in actual.items() if v != pins[k]} <= {
                "base",
                "base.gold",
                "base.compiled",
            }
            assert prior["qualified"].items() <= now["qualified"].items()
            assert prior["cross"] == now["cross"]
            assert now["records"] + len(now["held"]) + 1 == now["roots"] == 339
            assert now["attempted"] == (2 if name == stage else len(prior["held"]))
            if stage == "predicates-transfer":
                assert cases.keys() - set(now["new"]) == {
                    "spell_calm_emotions",
                    "spell_mage_armor",
                }
                assert now["held"]["spell_calm_emotions"] == "unbound base_slot"
                assert (
                    now["held"]["spell_mage_armor"] == "unbound requires_willing_target"
                )
                cases = {k: cases[k] for k in now["new"]}
            assert set(now["new"]) == cases.keys()
            assert now["held"].keys() == prior["held"].keys() - cases.keys()
            assert now["mutations"] >= prior["mutations"]
            check_cases(cases, now["qualified"])
            prior = now


def test_predicate_terms_are_independent():
    sample = dict(recipients_scope="self", ac_bonus=3, speed_multiplier=2)
    rule = compiler.lower(None, {"duration": True}, {"range": "Self"}, sample, {})
    assert not sample
    assert rule["context"]["rules"] == [
        dict(kind="adjust", field="ac", amount=3),
        dict(kind="multiply", value=2),
    ]
    for mutation in [
        dict(recipients_scope="unknown"),
        dict(ac_bonus=True),
        dict(somatic_failure_percent=101),
    ]:
        with pytest.raises(Review):
            compiler.lower(
                None,
                {"duration": True},
                {"range": "Self"},
                dict(recipients_scope="self") | mutation,
                {},
            )


def test_creation_inherits_body_evidence_and_renewal():
    receipt = load("entities-receipt")
    assert len(receipt["renewed"]) == 64
    assert receipt["renewed"] == load("entities-transfer-receipt")["renewed"]
    pages = load("pages")
    assert {x["page"] for x in pages["pages"]} == {166, 325, 326, 343}
    assert all(len(x["locator"]) == 64 and x["units"] for x in pages["pages"])
    assert len(load("entities")["templates"]) == 10
    with pytest.raises(Review):
        from semantic_lifting.entities import lower

        lower(
            None,
            {"level": 3},
            {"range": "10 feet", "mechanics": {"unresolved": True}},
            {"creation": "remains"},
            {},
        )
