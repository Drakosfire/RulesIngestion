import pytest

from semantic_lifting.attacks import inline_cantrip
from semantic_lifting.damage import Damage
from semantic_lifting.srd_program import Review, Slice


def source(**terms):
    graph = Slice(
        {
            "owner": {
                "attack_count": 1,
                "mechanics": {
                    "damage_type": "test",
                    "die_sides": 6,
                    "dice_by_level": {"1": 1, "8": 3},
                    **terms,
                },
            },
            "policy": {"mechanics": {"level_basis": "total_character_level"}},
        },
        [
            {
                "subject": "owner",
                "predicate": "uses_concept",
                "role": "character_level_scaling",
                "object": "policy",
            }
        ]
        + [
            {"subject": k, "predicate": "supported_by", "object": "proof"}
            for k in ("owner", "policy")
        ],
        {"proof": {}},
    )
    return Damage(graph, {})


def test_inline_growth_does_not_require_a_rider():
    result = inline_cantrip(source(), "owner", 0)
    assert result["growth"]["tiers"] == [(1, 1), (8, 3)]
    assert "on_hit" not in result


@pytest.mark.parametrize(
    "term",
    [
        {"ends": "start_of_casters_next_turn"},
        {"speed_reduction_feet": 5},
        {"another_rider": True},
    ],
)
def test_partial_rider_cannot_silently_degrade_to_damage(term):
    with pytest.raises(Review):
        inline_cantrip(source(**term), "owner", 0)
