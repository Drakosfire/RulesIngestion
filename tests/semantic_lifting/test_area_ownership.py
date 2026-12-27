from copy import deepcopy
import json
from pathlib import Path
import pytest
from evals.semantic_lifting.srd_effects.composition.occurrences.overlay import apply
from semantic_lifting.srd_program import Slice, Review

CONTROL = (
    Path(__file__).parents[2]
    / "evals/semantic_lifting/srd_effects/composition/area_composition/control.json"
)


def test_native_area_ownership():
    patch = json.loads(CONTROL.read_bytes())
    nodes = {}
    edges = []
    evidence = {}
    for key, claim in patch.items():
        nodes[key] = dict(
            type="Rule", mechanics={"existing": True}, semantics={"recipient": "area"}
        )
        nodes.update({v: {} for v in claim["links"].values()})
        edges.append(dict(subject="source", predicate="has_rule", object=key))
        for unit in claim["sources"]:
            evidence[unit] = {}
            edges.append(dict(subject=key, predicate="supported_by", object=unit))
    g = Slice(nodes, edges, evidence)
    missing = deepcopy(g)
    missing.evidence.popitem()
    with pytest.raises(Review, match="support"):
        apply(missing, patch)
    apply(g, patch)
    assert {nodes[k]["semantics"]["occurrence"] for k in patch} == {
        "boundary",
        "exposure",
    }
    for key, claim in patch.items():
        assert nodes[key]["mechanics"] == {"existing": True, **claim["facts"]}
        for role, target in claim["links"].items():
            assert g.concept(key, role) == target
    with pytest.raises(Review, match="overwrite"):
        apply(g, patch)
