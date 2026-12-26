import pytest
from semantic_lifting.save_grant import retry_policy, sensory
from semantic_lifting.reviewed import Review
from semantic_lifting.damage import Damage
from semantic_lifting.srd_program import Slice


def test_retry_is_optional_and_scoped():
    assert retry_policy({}, set()) is None
    data = dict(repeat_event="end_target_turn", success_ends_on_target=True)
    assert retry_policy(data.copy(), {"turn"})["success"] == "target"
    for bad in (
        {},
        dict(data, success_ends_on_target=False),
        dict(data, repeat_event="start"),
    ):
        with pytest.raises(Review):
            retry_policy(bad, {"turn"})


def test_hearing_requires_explicit_consequences():
    nodes = {
        "c": dict(condition_label="opaque"),
        "ability_check": {},
        "d": dict(
            cannot_hear=True,
            automatic_failure="ability_checks_requiring_hearing",
            mechanics={"attack_roll_modifiers": []},
        ),
    }
    edges = [dict(subject=k, predicate="supported_by", object="u") for k in nodes]
    edges.extend(
        [
            dict(
                subject="c",
                predicate="uses_concept",
                object="d",
                role="condition_definition",
            ),
            *(
                dict(subject="d", predicate="uses_concept", object=k)
                for k in ("c", "ability_check")
            ),
        ]
    )

    def read():
        return sensory(Damage(Slice(nodes, edges, {"u": {}}), {}), "c")

    assert read()["attack_roll_modifiers"] == []
    nodes["d"]["automatic_failure"] = "ability_checks_requiring_sight"
    with pytest.raises(Review):
        read()
