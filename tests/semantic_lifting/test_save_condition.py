import pytest

from semantic_lifting.damage import Damage
from semantic_lifting.save_condition import condition_terms
from semantic_lifting.srd_program import Review, Slice


@pytest.fixture
def policy():
    nodes = {
        "veil": {},
        "rule": {
            "cannot_see": True,
            "automatic_failure": "ability_checks_requiring_sight",
            "mechanics": {
                "attack_roll_modifiers": ["outgoing_disadvantage", "incoming_advantage"]
            },
        },
        "advantage": {},
        "disadvantage": {},
        "cancel": {"mechanics": {"opposed_mode": "normal"}},
    }
    edges = [
        {"subject": k, "predicate": "supported_by", "object": "proof"} for k in nodes
    ]
    for s, role, o in [
        ("failure", "failed_save_condition", "veil"),
        ("veil", "condition_definition", "rule"),
        ("rule", "same_roll_cancellation_context", "cancel"),
        *(("rule", "", k) for k in ("veil", "advantage", "disadvantage")),
    ]:
        edges.append(
            {"subject": s, "predicate": "uses_concept", "role": role, "object": o}
        )
    return Slice(nodes, edges, {"proof": {}})


def read(policy):
    return condition_terms(
        Damage(policy, {}),
        "failure",
        {"failed_condition": "Veil", "until": "end_caster_next_turn"},
    )


def test_independent_condition_identity(policy):
    assert read(policy)["name"] == "Veil"
    policy.evidence.clear()
    with pytest.raises(Review):
        read(policy)


@pytest.mark.parametrize(
    "key,change",
    [
        ("rule", {"cannot_see": 1}),
        ("rule", {"extra": True}),
        ("rule", {"automatic_failure": "all_checks"}),
        ("rule", {"mechanics": {"attack_roll_modifiers": ["incoming_advantage"]}}),
        ("cancel", {"mechanics": {"opposed_mode": "advantage"}}),
    ],
)
def test_reject_partial_or_conflicting_policy(policy, key, change):
    policy.nodes[key].update(change)
    with pytest.raises(Review):
        read(policy)
