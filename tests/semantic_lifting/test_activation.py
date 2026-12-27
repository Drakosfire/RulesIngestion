import pytest
from semantic_lifting import activation
from semantic_lifting.reviewed import Review


class Facts:
    def __init__(self, header):
        self.header = header
        self.values = dict(
            spell_long_cast=dict(
                minimum_minutes=1,
                each_caster_turn_action="Magic",
                requires_concentration=True,
                break_result="fails",
                retry="start_over",
                slot_expended_on_break=False,
            ),
            combat_round_duration=dict(approx_seconds=6),
            spell_ritual_general=dict(
                slots_spent=0,
                requires_ritual_tag=True,
                prepared_by_default=True,
                additional_minutes=10,
            ),
            bonus_action_timing=dict(
                default="choose_on_own_turn",
                own_turn_only=True,
                blocked_when_cannot_act=True,
            ),
            bonus_action_grant=dict(requires_explicit_grant=True),
            bonus_action_limit=dict(max_per_own_turn=1),
            spell_casting_time_triggers=dict(
                bonus_action_requires_trigger_if_entry_specifies=True,
                reaction_requires_entry_trigger=True,
            ),
        )

    def node(self, k):
        return {}

    def field(self, k, path):
        return self.header

    def mechanics(self, k):
        return self.values[k]


def test_ritual_does_not_replace_normal_cast():
    facts = Facts("1 hour or Ritual")
    result = activation.project(facts, "x", {})
    assert result["ritual"]["turns"] == 700 and result["extended"]["turns"] == 600
    facts.values["spell_long_cast"]["slot_expended_on_break"] = True
    with pytest.raises(Review):
        activation.project(facts, "x", {})


@pytest.mark.parametrize(
    "header",
    ["Reaction, if something happens", "Bonus Action, maybe", "Action or 8 hours", ""],
)
def test_no_fallback(header):
    with pytest.raises(Review):
        activation.project(Facts(header), "x", {})


def test_hit_binds_target():
    b = activation.project(
        Facts(
            "Bonus Action, which you take immediately after hitting a creature with a weapon"
        ),
        "x",
        {},
    )["bonus"]
    assert b["after"] == "hit" and b["creature"] and b["kinds"] == ["weapon"]
