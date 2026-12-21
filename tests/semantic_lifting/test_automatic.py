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


def profile():
    facts = Facts.__new__(Facts)
    facts.root = "veil"
    facts.refs = {}
    facts.evidence = {}
    for line in """kind veil spell
maintained_by veil focus
test_failure initial still
test_failure repeat inert
initial_until target next_turn_end
repeat_when target next_turn_end
repeat_until target duration
repeat_success target unspecified
loss_ends focus creator_effect
breaks still focus
entails inert still
entails inert down
persists inert down
target_end veil damage
target_end veil wake_action_5ft
can_choose_failure save without_roll
conflict exception overrides_general
auto_pass initial stone
auto_pass repeat stone""".splitlines():
        op, subject, value = line.split()
        facts.refs.setdefault((op, subject), {})[value] = {op}
        facts.evidence[op] = [{}]
    return facts


def test_profile_is_role_based():
    from semantic_lifting.automatic_slice import lower
    facts = profile()
    with pytest.raises(Review, match="priority"):
        lower(facts)
    assert set(facts.derive_priority({"auto_pass"})) == {"initial", "repeat"}
    graph = lower(facts)
    program, refs = graph.compile()
    assert program.first == "still" and program.repeat == "inert"
    assert program.persists == {"down"} and program.breaks == {"still"}
    assert refs["@priority"] == {"auto_pass", "conflict", "can_choose_failure"}
    graph.evidence.pop("breaks")
    with pytest.raises(Review, match="uncited"):
        graph.compile()


@pytest.mark.parametrize("role", list(profile().refs))
def test_no_inference_from_missing_role(role):
    from semantic_lifting.automatic_slice import lower
    facts = profile()
    del facts.refs[role]
    with pytest.raises(Review):
        facts.derive_priority({"auto_pass"})
        lower(facts)


@pytest.mark.parametrize("local", [set(), {"auto_pass", "conflict"}, {"auto_pass", "can_choose_failure"}])
def test_unsupported_priority(local):
    with pytest.raises(Review):
        profile().derive_priority(local)
