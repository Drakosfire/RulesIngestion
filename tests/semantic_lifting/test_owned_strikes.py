"""Synthetic owners test the profile boundary without the SRD source."""

from copy import deepcopy
import json
import pytest
from semantic_lifting import common_program, owned_strikes
from semantic_lifting.reviewed import Review, Slice
from evals.semantic_lifting.srd_effects.composition.foundations.owned_strikes import (
    overlay,
)
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog


def graph():
    # No character stats, item selection, training, or registered identities.
    rules = json.loads(
        (catalog.HERE.parent / "foundations/owned_strikes/roles.json").read_bytes()
    )
    rules["terms"]["payment"] = {"pool": "effort", "amount": 2}
    values = {
        "permission": {"listed_actions_supplement_general": True},
        "pattern": {"hit_or_miss_outcomes": ["hit", "miss"]},
        "damage": {"resolution_modes": ["fixed", "rolled"]},
        "critical": {"hits": True, "critical": True, "natural_roll": 12},
        "miss": {"hits": False, "critical": False, "natural_roll": 1},
        "critical_damage": {
            "includes_other_attack_dice": True,
            "modifier_applications": 1,
            "dice_rolls_each": 3,
        },
    }
    # Replace the standard rule identities as well.
    roles = {k: "term" + str(i) for i, k in enumerate(rules["roles"])}
    rules["roles"] = roles
    rules["modes"] = {"melee": "near"}
    nodes = {v: dict(id=v, mechanics=values.get(k, {})) for k, v in roles.items()}
    nodes[roles["compare"]]["comparison"] = "gte"
    nodes.update(
        near={"id": "near"},
        actor=dict(id="actor", definition_witness={"source": "fixture"}),
        test=dict(
            id="test",
            component_witnesses=[
                dict(owner="actor", section="Actions", page=1, x=2, y=3)
            ],
        ),
    )
    edges = [dict(subject=k, predicate="supported_by", object="u") for k in nodes]
    edges.append(dict(subject="test", predicate="component_of", object="actor"))
    units = {"u": "fixture"}
    reviewed = {
        "1@2,3": dict(
            mode="melee",
            attack_bonus=-1,
            damage=dict(type="Wind", amount=3, dice="1d8-1"),
            distances=dict(melee=[2]),
        )
    }
    g = Slice(nodes, edges, {"u": {}})
    return overlay.enrich(g, units, rules, reviewed, "fixture"), units


def test_opaque_identity_and_pricing():
    g, u = graph()
    rows, holds = {}, {}
    owned_strikes.extend(g, u, common_program.SCHEMA, rows, holds)
    t = rows["test"]["program"]["ports"]["offer"]
    assert t["cost"] == dict(pool="effort", amount=2)
    assert t["multiplier"] == 3 and t["natural"][1]["natural_roll"] == 12
    assert t["profile"]["damage"] == dict(
        kind="Wind", average=3, dice=1, sides=8, modifier=-1
    )
    assert t["profile"]["owner"] == "actor" and holds == {"test": {}}
    with pytest.raises(Review, match="conflicting program"):
        owned_strikes.extend(g, u, common_program.SCHEMA, rows, holds)


def test_changed_dependencies_refuse_action():
    original, u = graph()
    for change in ["owner", "count", "source", "role", "new_term", "evidence"]:
        g = deepcopy(original)
        if change == "owner":
            g.nodes["test"]["component_witnesses"][0]["owner"] = "different"
        if change == "count":
            g.nodes["test"]["strike_fields"]["damage"]["amount"] = 4
        if change == "source":
            g.nodes["actor"]["definition_witness"]["source"] = "changed"
        if change == "role":
            g.edges.pop()
        if change == "new_term":
            g.nodes["test"]["additional"] = True
        if change == "evidence":
            g.evidence["u"]["page"] = 99
        rows, holds = {}, {}
        owned_strikes.extend(g, u, common_program.SCHEMA, rows, holds)
        assert not rows and holds["test"]


def test_fixed_and_dice_are_distinct():
    assert owned_strikes.pool(dict(type="Wind", amount=4, dice=None)) == dict(
        kind="Wind", fixed=4
    )
    for invalid in ["0d6", "1d0", "1d8 + d6", "1d8+2+1", "2d4 or 1d6"]:
        with pytest.raises(Review):
            owned_strikes.pool(dict(type="Wind", amount=4, dice=invalid))
    with pytest.raises(Review, match="conflicting field"):
        overlay.terms(
            {"attack_bonus": 1},
            {"attack_bonus": True, "mode": "melee", "distances": {"melee": [1]}},
        )


def test_ordered_components_keep_one_hit_and_one_cost():
    g, u = graph()
    n = g.nodes["test"]
    first = n["strike_fields"]["damage"]
    parts = [
        first,
        dict(type="Ice", amount=4, dice=None),
        dict(type="Wind", amount=2, dice="1d4"),
    ]
    n["strike_fields"]["damage"] = parts

    def compile_action(refresh=True):
        reader = owned_strikes.Reader(g, u)
        if refresh:
            n["strike_review"] = reader.proof("test")[0]
        return reader.compile("test", common_program.SCHEMA)["program"]["ports"][
            "offer"
        ]

    offer = compile_action()
    assert offer["profile"]["damage"] == {
        "components": [
            dict(kind="Wind", average=3, dice=1, sides=8, modifier=-1),
            dict(kind="Ice", fixed=4),
            dict(kind="Wind", average=2, dice=1, sides=4, modifier=0),
        ]
    }
    assert offer["cost"] == dict(pool="effort", amount=2)
    assert offer["multiplier"] == 3
    parts.reverse()
    with pytest.raises(Review, match="changed strike"):
        compile_action(False)
    for value in (
        [],
        [first],
        [first, {}],
        [first, [first]],
        [first, dict(first, when="later")],
        [first, dict(first, amount=True)],
    ):
        n["strike_fields"]["damage"] = value
        with pytest.raises(Review):
            compile_action()


def test_conditional_hit_reuses_a_shared_grant_and_requires_its_defining_edge():
    g, u = graph()
    facts = {
        "scale": dict(
            ordered_property={
                "property": "stability",
                "values": ["fragile", "ordinary", "anchored"],
            }
        ),
        "prone": {},
        "effect": dict(
            mechanics=dict(
                close_distance_ft=2,
                righting_divisor=3,
                requires_speed=True,
                outgoing_disadvantage=True,
            )
        ),
        "glossary_crawling_cost": dict(mechanics=dict(extra_feet=2)),
        "prevention": dict(prevents_condition=True),
        "opposition": dict(mechanics=dict(opposed_mode="normal")),
    }
    for name, terms in facts.items():
        g.nodes[name] = dict(id=name, **terms)
        g.edges.append(dict(subject=name, predicate="supported_by", object="u"))
    link = dict(subject="prone", predicate="has_rule", object="effect")
    g.edges.extend(
        [link, dict(subject="effect", predicate="uses_concept", object="opposition")]
    )
    for role, target, value in (
        ("hit_filter", "scale", dict(maximum="ordinary")),
        ("hit_grant", "prone", dict(condition="Prone", impairment_ends="stand")),
        ("hit_definition", "effect", None),
        ("hit_movement", "glossary_crawling_cost", None),
        ("hit_immunity", "prevention", None),
        ("hit_opposed", "opposition", None),
    ):
        e = dict(
            subject="test", object=target, predicate="uses_concept", strike_role=role
        )
        if value is not None:
            e["strike_term"] = value
        g.edges.append(e)
    g.nodes["test"]["strike_review"] = owned_strikes.Reader(g, u).proof("test")[0]
    rows, holds = {}, {}
    owned_strikes.extend(g, u, common_program.SCHEMA, rows, holds)
    offer = rows["test"]["program"]["ports"]["offer"]
    assert offer["profile"]["on_hit"] == dict(
        when=dict(
            property="stability",
            domain=["fragile", "ordinary", "anchored"],
            accept=["fragile", "ordinary"],
        ),
        grant=dict(label="Prone", until="stand", near=2, stand=3, crawl=2),
    )
    assert offer["cost"] == dict(pool="effort", amount=2)
    for change in ("missing", "permuted", "stale"):
        bad = deepcopy(g)
        if change == "missing":
            bad.edges.remove(link)
        elif change == "permuted":
            bad.nodes["scale"]["ordered_property"]["values"].reverse()
        else:
            bad.nodes["effect"]["mechanics"]["righting_divisor"] = 4
        rows, holds = {}, {}
        owned_strikes.extend(bad, u, common_program.SCHEMA, rows, holds)
        assert not rows and holds["test"]
