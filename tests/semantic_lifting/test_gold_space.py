import json
import pytest
from semantic_graph import encode, pin
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.srd_program import Slice, Review


def sample():
    g = Slice(
        {
            "x": dict(id="x", mechanics=dict(n=2), semantics=dict(maintains="y")),
            "y": dict(id="y"),
        },
        [
            dict(subject="x", predicate="uses_concept", object="y", scope=dict(step=1)),
            dict(subject="x", predicate="uses_concept", object="y", role="other"),
            dict(subject="x", predicate="supported_by", object="r"),
        ],
        {"r": dict(page=4)},
    )
    return g, project_gold(g, {"r": "evidence"}, release="archive", overlays=[])


def test_graph():
    g, data = sample()
    assert read_gold(data, pin(data)) == (g, {"r": "evidence"})


@pytest.mark.parametrize("what", ["support", "hidden", "duplicate", "field", "source"])
def test_partial_or_unauthorized(what):
    _, raw = sample()
    doc = json.loads(raw)
    a = doc["graph"]["assertions"]
    if what == "support":
        a.pop()
    if what == "hidden":
        a[0]["metadata"]["visibility"] = {"kind": "labels_any", "labels": ["x:secret"]}
    if what == "duplicate":
        a.append(a[0])
    if what == "field":
        a[0]["metadata"]["domain_metadata"][0]["payload"] = ["id"]
    if what == "source":
        doc["graph"]["sources"]["units"].clear()
    data = encode(doc)
    with pytest.raises((ValueError, Review)):
        read_gold(data, pin(data))
