"""Guard the offline registration even on machines without the private inputs."""

import json
import os
from pathlib import Path

import pytest


def test_registered_linked_refuses_changed_runtime(monkeypatch):
    root = os.getenv("DUNGEON_RESEARCH_ROOT")
    if not root:
        pytest.skip("needs shared preflight")
    monkeypatch.syspath_prepend(root)
    from Research.preflight import gate

    path = Path("evals/semantic_lifting/srd_effects/composition/foundation/linked.json")
    plan = json.loads(path.read_text())
    record = gate.load(Path(root) / "Research/preflight/catalog.json")[
        "srd-linked-outcomes-v4"
    ]
    pinned = plan["freeze"]
    actual = dict(bindings=pinned["treatment"])
    gate.validate(record, plan, actual, pinned)
    with pytest.raises(ValueError, match="Frozen"):
        gate.validate(record, plan, actual, dict(pinned, runtime="changed"))
    with pytest.raises(ValueError):
        gate.verify_measurements(gate.requirements(record, actual), dict(controls=7))


def test_page_alone_cannot_support_a_rule():
    from semantic_lifting.common_terms import with_locations
    from semantic_lifting.srd_program import Slice

    loc = "pdf:" + "a" * 64 + ":5:" + "b" * 64
    edge = dict(subject="r", predicate="supported_by", object=loc)
    refs = {"unit": {"pdf_page": 5}}
    assert loc not in with_locations(Slice({}, [edge], refs)).evidence
    edges = [edge, dict(edge, object="unit")]
    assert loc in with_locations(Slice({}, edges, refs)).evidence
    assert loc not in refs
    assert (
        loc not in with_locations(Slice({}, edges, {"unit": {"pdf_page": 6}})).evidence
    )
    assert (
        loc
        not in with_locations(
            Slice({}, [*edges, dict(edge, subject="z")], refs)
        ).evidence
    )
