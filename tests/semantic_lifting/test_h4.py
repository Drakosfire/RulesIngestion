"""Compiler isolation. Synthetic identifiers are deliberately unrelated to the SRD."""

from semantic_lifting.srd_program import Slice, Review
from semantic_lifting.reviewed import compile_route, build
import pytest


def sample():
    g = Slice(
        {"n": {"v": 2}, "t": {}},
        [
            dict(subject="n", predicate="supported_by", object="e"),
            dict(subject="n", predicate="uses_concept", role="when", object="t"),
        ],
        {"e": {}},
    )
    p = {
        "inputs": {},
        "shared": {"steps": [["a", "copy", "$n.v"]]},
        "initial_save": {
            "steps": [["b", "copy", "$n:when"]],
            "binds": dict(
                provider="n", recipient="n", proficiency="n", modifier="n", ability="a"
            ),
        },
    }
    return g, p


def test_role_and_origin():
    g, p = sample()
    r = compile_route(g, p, {"id": "origin", "steps": []})
    assert r["proof"] == {"n": ["e"]} and r["values"] == {"n.v": 2, "n:when": "t"}
    assert r["hold"] is None and r["steps"][1][2] == "$n:when"


@pytest.mark.parametrize(
    "issue", ["evidence", "conflict", "missing", "unknown", "order", "assertion"]
)
def test_incomplete_proof_holds_route(issue):
    g, p = sample()
    if issue == "evidence":
        g.evidence.clear()
    if issue == "conflict":
        g.edges.append(dict(g.edges[-1], object="other"))
    if issue == "missing":
        g.edges.pop()
    if issue == "unknown":
        p["shared"]["steps"][0][-1] = "@secret"
    if issue == "order":
        p["shared"]["steps"][0][-1] = "%b"
    if issue == "assertion":
        p["shared"]["requires"] = {"n.v": 4}
    result = compile_route(g, p, {"id": "origin", "steps": []})
    assert result["hold"] and not result["steps"]


def test_unreviewed():
    g, p = sample()
    p.update(schema_version="reviewed_bindings_v1", review=dict(disposition="waiting"))
    with pytest.raises(Review):
        build(g, p, "x", "pdf")
