"""Immediate saves with a separately timed condition and no damage."""

from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import Review


def condition_terms(r, owner, data):
    condition = r.concept(owner, "failed_save_condition")
    name = data["failed_condition"]
    require(isinstance(name, str) and condition == name.lower(), "condition identity")
    return definition(r, condition, name, data["until"])


def definition(r, condition, name, until):
    """Follow the concept, independent of the event that applied it."""
    rule = r.concept(condition, "condition_definition")
    r.node(condition)
    policy = r.node(rule)
    links = r.links(rule, "uses_concept")
    context = r.concept(rule, "same_roll_cancellation_context")
    cancel = r.mechanics(context)
    modes = r.mechanics(rule)
    require(cancel.get("opposed_mode") == "normal", "roll cancellation")
    if "ability_check_modifiers" in modes:
        require(
            modes
            == {
                "attack_roll_modifiers": ["outgoing_disadvantage"],
                "ability_check_modifiers": ["disadvantage"],
            }
            and policy.keys() <= {"id", "type", "claim", "mechanics"}
            and {condition, "disadvantage"} <= links,
            "unsupported check policy",
        )
        r.node("disadvantage")
        immunity = r.concept(rule, "immunity")
        require(r.field(immunity, "prevents_condition") is True, "condition immunity")
        return dict(
            name=name,
            until=until,
            opposed_mode=cancel["opposed_mode"],
            prevents_condition=True,
            **modes,
        )
    require({condition, "advantage", "disadvantage"} <= links, "roll roles")
    for role in ("advantage", "disadvantage"):
        r.node(role)
    require(
        modes
        == {"attack_roll_modifiers": ["outgoing_disadvantage", "incoming_advantage"]}
        and policy.keys()
        <= {"id", "type", "claim", "mechanics", "cannot_see", "automatic_failure"}
        and policy.get("cannot_see") is True
        and policy.get("automatic_failure") == "ability_checks_requiring_sight"
        and cancel.get("opposed_mode") == "normal",
        "unsupported condition policy",
    )
    return dict(
        name=name,
        until=until,
        cannot_see=policy["cannot_see"],
        automatic_failure=policy["automatic_failure"],
        opposed_mode=cancel["opposed_mode"],
        **modes,
    )


def lower(graph, key):
    r = Damage(graph, {})
    owner = r.single(key, "has_rule")
    terms, modes = casting_terms(r, key)
    root = r.node(key)
    require(
        not modes
        and root.keys()
        <= {
            "id",
            "type",
            "claim",
            "kind",
            "name",
            "level",
            "casting_time",
            "classes",
            "components",
            "duration",
            "range",
            "school",
        }
        and not r.links(key, "deals_damage")
        and root.get("casting_time") == "Action"
        and root.get("range") == "Self"
        and root.get("duration") == "Instantaneous"
        and isinstance(root.get("components"), str)
        and root["components"]
        and terms["level"] > 0
        and terms["price"] == terms["turn_limit"] == 1,
        "casting terms",
    )
    node = r.node(owner)
    data = r.mechanics(owner)
    if "semantics" in node:
        require(
            node["semantics"] == {"delivery": "cone", "audience": "unrestricted"},
            "condition scope",
        )
    require(
        node.keys()
        <= {
            "id",
            "type",
            "claim",
            "mechanics",
            "slot_effect_policy",
            "recipients",
            "successful_save",
            "semantics",
        }
        and node.get("slot_effect_policy") == "fixed"
        and node.get("recipients") == "simultaneous"
        and node.get("successful_save") == "none"
        and data.keys() == {"cone_feet", "failed_condition", "save", "until"}
        and type(data["cone_feet"]) is int
        and data["cone_feet"] > 0
        and data["save"]
        in (
            "Strength",
            "Dexterity",
            "Constitution",
            "Intelligence",
            "Wisdom",
            "Charisma",
        )
        and data["until"] == "end_caster_next_turn",
        "unsupported consequence",
    )
    require("creature" in r.links(owner, "uses_concept"), "recipient")
    r.node("creature")
    for role, expected in (
        ("resolution", "saving_throw"),
        ("expires_by_turn", "initiative_order"),
        ("area_shape", "glossary_cone"),
    ):
        require(r.concept(owner, role) == expected, role)
        r.node(expected)
    terms.update(
        op="save_condition",
        target="simultaneous",
        range=root["range"],
        casting_time=root["casting_time"],
        components=root["components"],
        cone_feet=data["cone_feet"],
        ability=data["save"],
        on_failure=condition_terms(r, owner, data),
    )
    return {"id": key, "steps": [terms], "proof": r.proof, "edges": sorted(r.edges)}


def extend(graph, found):
    result = dict(found)
    for key, (routes, holds) in found.items():
        if not any(
            "slot_effect_policy" in graph.nodes.get(o, {})
            for o in graph.links(key, "has_rule")
        ):
            continue
        require(not routes, "competing condition route")
        try:
            result[key] = ({"condition": lower(graph, key)}, holds)
        except Review as exc:
            result[key] = (routes, {**holds, "condition": str(exc)})
    return result
