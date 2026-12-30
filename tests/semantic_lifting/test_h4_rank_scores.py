import json
from pathlib import Path
import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.rank_scores import facts
from semantic_lifting.srd_program import Slice


def game():
    policy = dict(
        assignment="pilot",
        dimensions="traits",
        generate="choose",
        adjust="bonus",
        lookup="record",
        family="crew",
    )
    n = dict(
        pilot={},
        traits={},
        choose={},
        bonus=dict(
            mechanics=dict(
                patterns=[[1, 0]], score_cap=9, eligibility_basis="selected_background"
            )
        ),
        record={},
        reflex=dict(ability_label="Reflex"),
        force=dict(ability_label="Force"),
        progress=dict(rank_policy={}),
        table={},
        bag=dict(op="permutation", values=[3, 3]),
        pick=dict(
            budget=3,
            mechanics=dict(
                score_count=2,
                table="prices",
                unspent_points="source_does_not_require_exhaustion",
            ),
        ),
        prices=dict(costs={"2": 0, "3": 2}),
        dice=dict(
            mechanics=dict(score_count=2, dice_per_score=2, die_sides=4, keep_highest=1)
        ),
        deck=dict(
            definition_witness=dict(family="crew", title="Deck"),
            ability_scores=["Force", "Reflex"],
        ),
    )
    g = Slice(n, [], {"page": {}})

    def join(subject, obj, role="context", predicate="uses_concept"):
        g.edges.append(
            dict(subject=subject, predicate=predicate, role=role, object=obj)
        )

    for k in n:
        join(k, "page", predicate="supported_by")
    for k in ("force", "reflex"):
        join("traits", k, "ability")
        join("progress", k, predicate="training_axis")
    join("pilot", "bonus")
    join("progress", "table", "modifier", "growth_basis")
    join("record", "table", "canonical_score_modifier_lookup")
    for k in ("bag", "pick", "dice"):
        join("choose", k)
    join("pick", "prices")
    return g, policy


def test_assignments_preserve_multiplicity_and_transfer():
    g, p = game()
    edge, port = facts(g, p)
    assert port["methods"]["array"]["values"] == [3, 3]
    assert port["methods"]["roll"] == dict(count=2, sides=4, keep=1)
    assert port["domains"] == dict(deck=dict(label="Deck", allowed=["force", "reflex"]))
    g.nodes["deck"]["ability_scores"].reverse()
    changed, other = facts(g, p)
    assert changed != edge and other == port


@pytest.mark.parametrize(
    "owner,changes",
    [
        ("bag", dict(values=[True, 3])),
        ("pick", dict(budget=-1)),
        ("deck", dict(ability_scores=["Force", "Force"])),
        ("deck", dict(ability_scores=["Other", "Force"])),
        ("deck", dict(mechanics=dict(ability_scores=["Force", "Reflex"]))),
        ("force", dict(ability_label="Reflex")),
        ("prices", dict(costs={"03": 1})),
        ("prices", dict(costs={"3": True})),
    ],
)
def test_bad_values(owner, changes):
    g, p = game()
    g.nodes[owner].update(changes)
    with pytest.raises(Review):
        facts(g, p)


def test_missing_evidence():
    g, p = game()
    g.evidence.clear()
    with pytest.raises(Review):
        facts(g, p)


def test_results():
    summary = json.loads(
        Path(
            "evals/semantic_lifting/srd_effects/composition/foundations/rank_scores/summary.json"
        ).read_bytes()
    )
    assert summary["stats"] == dict(
        prior=174,
        sources=4,
        transfers=3,
        invalid=42,
        adjustments=28,
        array=720,
        points=262144,
        rolls=1296,
    )
