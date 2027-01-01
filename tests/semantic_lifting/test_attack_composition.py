from copy import deepcopy

import pytest

from semantic_lifting.reviewed import Review, digest, canonical
from evals.semantic_lifting.srd_effects.composition.foundations.attack_composition.audit import (
    dependency,
    membership,
    shape,
    repeat_evidence,
    compare,
)


def test_full_clause_required_including_choice_qualifiers():
    assert shape("The knight makes three Ice Hammer attacks.") == (
        "repeat",
        ("Ice Hammer",),
    )
    for join in ("and", "or"):
        assert shape(
            f"The knight makes two attacks, using Ice Hammer {join} Sword in any combination."
        ) == ("choice", ("Ice Hammer", "Sword"))
    assert (
        shape("The knight makes one Hammer attack and one Sword attack.")[0] == "pair"
    )
    for text in (
        "two Hammer or Sword attacks.",
        "two Hammer attacks. It can replace one.",
        "two Hammer attacks and uses Fear.",
        "two Hammer attacks if prepared.",
    ):
        assert shape("The knight makes " + text) == ("review", ())


def test_same_title_does_not_grant_a_foreign_child():
    local = {("a", "Claw"): ["c"], ("b", "Claw"): ["d"]}
    assert dependency(["Claw"], "a", local, {"d": "b"}, {"d"}) == ("held_child", ["c"])
    assert dependency(["Claw"], "a", local, {"c": "a"}, {"d"}) == ("candidate", ["c"])
    assert dependency(["Claw"], "a", local, {"c": "a"}, {"c"}) == ("referenced", ["c"])
    local["a", "Claw"].append("e")
    assert dependency(["Claw"], "a", local, {"c": "a"}, {"c"}) == ("unresolved", [])


def test_count_and_owner_must_match_across_authoring_shapes():
    row = dict(owner="a", children=["c"])

    def check(m):
        return repeat_evidence(row, "The knight makes two Claw attacks.", m)

    assert check({}) == "missing"
    for m in [
        dict(count=2, attack="c"),
        dict(multiattack=dict(x="c", x_count=2)),
        dict(options=[["c", "c"]], owner="a"),
    ]:
        assert check(m) == "match"
    for m in [
        dict(count=2.0, attack="c"),
        dict(multiattack=dict(x="c", x_count=3)),
        dict(options=[["c", "c"]], owner="b"),
    ]:
        assert check(m) == "conflict"
    assert check(dict(count=2, attack="c", other=True)) == "review"


def test_bundled_occurrences_keep_each_dependency():
    records = {
        p: dict(key="shared", owner="a", section="Actions", mode=m)
        for p, m in [("1", "other"), ("2", "melee")]
    }
    out = compare(
        records,
        {"1": "The knight makes two Claw attacks.", "2": "The target has a condition."},
        {"1": "Multiattack.", "2": "Claw."},
        {"1", "2"},
        {},
        {},
    )
    assert out["held"] == {"2": ["condition"]}
    assert out["sequences"]["1"]["shape"] == "bundled"


def test_membership_fails_closed_when_release_or_catalog_changes():
    p = {"ports": {"offer": {"profile": {"owner": "a"}}}, "held": []}
    roster = dict(
        programs=dict(c=p),
        actors=dict(a=dict(actions=dict(c=dict(at="1", sha256=digest(canonical(p)))))),
    )
    rows = dict(
        c=dict(
            component_owner="a",
            related_capability="proof | Combat service hit, debit and Undo",
        )
    )
    records = {"1": dict(key="c", owner="a", mode="melee")}
    assert membership(roster, rows, records) == {"c": "a"}
    with pytest.raises(Review, match="changed grants"):
        membership(roster, {**rows, "d": rows["c"]}, records)
    changed = deepcopy(roster)
    changed["programs"]["c"]["held"] = ["review"]
    with pytest.raises(Review, match="changed program"):
        membership(changed, rows, records)
    with pytest.raises(Review, match="foreign action"):
        membership(roster, rows, {"1": dict(key="c", owner="b", mode="melee")})
