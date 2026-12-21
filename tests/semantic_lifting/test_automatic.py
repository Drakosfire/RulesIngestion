import pytest
from semantic_lifting.automatic_source import grounded, digest, Index
from semantic_lifting.automatic_facts import Facts
from semantic_lifting.composition import Review


def test_source_binding():
    ref = dict(key="ref", physical=1, chars=[3, 6], sha256=digest(b"abc"))
    row = dict(binding=dict(citations=[ref]), rejection=None, evidence=[dict(quote="abc")])
    assert grounded(row, ["ref"], {(1, "ref")})
    assert not grounded(row, ["ref"], {(2, "ref")})
    row["evidence"][0]["quote"] = "abd"
    assert not grounded(row, ["ref"], {(1, "ref")})


def test_identity():
    idx = Index.__new__(Index)
    idx.sections = {"Fog": {"1"}, "fog": {"2"}}
    with pytest.raises(Review):
        idx.select(["Fog"])
    idx.sections.pop("fog")
    idx.rows = {"1": dict(binding=dict(citations=[{}]), evidence=[dict(quote="Fog")])}
    fact = dict(op="test_failure", subject="initial", value="cold", refs=["C1"])
    candidate = dict(start="Fog", selected=[], aliases={"C1": "1"}, reviewed=dict(facts=[fact]))
    with pytest.raises(Review, match="endpoint"):
        Facts(candidate, idx)
    fact["refs"] = ["C2"]
    with pytest.raises(Review, match="citation"):
        Facts(candidate, idx)
