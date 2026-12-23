import pytest

from semantic_lifting.damage import Damage
from semantic_lifting.direct_save import direct_policy
from semantic_lifting.srd_program import Review, Slice


def sample(exceptions):
    nodes = {}
    edges = []

    def add(key, fields, links=(), roles=()):
        nodes[key] = fields
        edges.append({"subject": key, "predicate": "supported_by", "object": "proof"})
        for role, dst in [*(("", k) for k in links), *roles]:
            edges.append(
                {
                    "subject": key,
                    "predicate": "uses_concept",
                    "object": dst,
                    "role": role,
                }
            )

    add("creature", {})
    add("path", {"mechanics": {"blocking_cover": "Total Cover"}}, ["total_cover"])
    labels = {"half": "Half Cover", "three_quarters": "Three-Quarters Cover"}
    for degree, value in [("half", 2), ("three_quarters", 5)]:
        add(degree + "_cover", {"claim": labels[degree]})
        add(
            degree,
            {"mechanics": {"direct_targeting": True, "dex_save_bonus": value}},
            [degree + "_cover", "dexterity", "saving_throw"],
        )
    add("total", {"mechanics": {"direct_targeting": False}}, ["total_cover"])
    add(
        "table",
        {
            "mechanics": {
                "degrees": ["none", "half", "three_quarters", "total"],
                "bonuses": {"half": 2, "three_quarters": 5},
            }
        },
        roles=[("degree_policy", d) for d in [*labels, "total"]],
    )
    add(
        "x",
        {
            "mechanics": {
                "requires_visible_target": True,
                "ignored_save_cover": [labels[x] for x in exceptions],
            }
        },
        [x + "_cover" for x in exceptions],
        [("recipient", "creature"), ("path", "path"), ("cover_policy", "table")],
    )
    return Slice(nodes, edges, {"proof": {}})


def resolve(g):
    return direct_policy(
        Damage(g, {}),
        "x",
        {
            "type": "Fire",
            "save": "Dexterity",
            "base_d6": 1,
            "dice_at_minimum_character_level": {"1": 1, "5": 2},
        },
    )


@pytest.mark.parametrize(
    "exceptions,half,heavy",
    [
        ([], 2, 5),
        (["half"], 0, 5),
        (["three_quarters"], 2, 0),
        (["half", "three_quarters"], 0, 0),
    ],
)
def test_only_named_cover_changes(exceptions, half, heavy):
    assert resolve(sample(exceptions)) == {
        "visible": True,
        "blocked": ["total"],
        "save_bonus": {"none": 0, "half": half, "three_quarters": heavy},
    }


def test_path_cannot_be_waived():
    g = sample([])
    g.nodes["total"]["mechanics"]["direct_targeting"] = True
    with pytest.raises(Review):
        resolve(g)
