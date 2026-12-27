"""Public contract checks for the frozen area comparison."""

import json
from copy import deepcopy
import pytest
from semantic_lifting.srd_program import Slice, Review
from evals.semantic_lifting.srd_effects.composition.area_composition.transfer import (
    graph,
)


def sample():
    return Slice(
        {
            "root": {},
            "term": dict(semantics={"delivery": "sphere"}, mechanics={"movement": 10}),
        },
        [
            dict(subject="root", predicate="has_rule", object="term"),
            dict(subject="term", predicate="supported_by", object="unit"),
        ],
        {"unit": {}},
    )


def test_inventory_preserves_unfamiliar_fields_and_roles():
    g = sample()
    before = deepcopy(g)
    assert graph.inventory(g, {"root"}) == {"root": ["term"]}
    with pytest.raises(Review):
        graph.inventory(g, {"root"})
    assert g.nodes["term"]["semantics"].pop("area_fields") == ["movement"]
    assert g == before


def test_qualification_is_additive():
    g = sample()
    with pytest.raises(Review, match="overwritten"):
        graph.qualify(g, "root", "term", "boundary", {"movement": 0})
    g.edges.pop()
    with pytest.raises(Review, match="uncited"):
        graph.qualify(g, "root", "term", "boundary", {})


def test_alias_requires_exact_value():
    with pytest.raises(Review):
        graph.replace({"once": True}, "once", 1)
    with pytest.raises(Review):
        graph.replace({"first": 1, "second": 2}, "first", 1, second=1)


def test_cloud_oracles_distinguish_crossing_from_entry():
    suites = json.loads((graph.HERE / "cases.json").read_bytes())
    assert suites.keys() == graph.CLOUDS.keys()
    for suite in suites.values():
        cases = suite["cases"]
        assert sum(bool(c.get("expect")) for c in cases) == 7
        assert len(cases) == 18
        assert any(
            e["kind"] == graph.CROSSING
            for c in cases
            if "expect" not in c
            for e in c.get("events", [])
        )


def test_frozen_comparison_inherits_exact_reference():
    from hashlib import sha256

    def pin(p):
        return sha256(p.read_bytes()).hexdigest()

    def frozen(p):
        return json.loads(p.read_bytes())["freeze"]

    folder = graph.HERE
    old = frozen(folder.parent / "transfer-plan.json")
    trial = frozen(folder / "plan.json")
    motion = frozen(folder / "motion-plan.json")
    assert old.items() <= trial.items() <= motion.items()
    assert motion.keys() - trial.keys() == {"trial", "motion"}
    assert trial["area_report"] == pin(folder.parent / "receipt.json")
    assert (
        trial["area_gold"]
        == json.loads((folder.parent / "receipt.json").read_bytes())["graph"]
    )
    assert trial["bindings"] == pin(
        folder.parents[1] / "occurrences/transfer/bindings.json"
    )
    for key, file in {
        "study": "study.py",
        "motion": "motion.py",
        "graph_edit": "graph.py",
        "suite": "cases.json",
    }.items():
        assert motion[key] == pin(folder / file)
