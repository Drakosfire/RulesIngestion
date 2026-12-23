"""Project a reaction window only. Never authorize a cast from this projection."""

from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage
from semantic_lifting.reviewed import canonical, digest, require


def project_window(graph, key, units):
    r = Damage(graph, {})
    root = r.node(key)
    event = root.get("reaction_event")
    require(
        root.get("kind") == "Spell"
        and isinstance(event, dict)
        and set(event)
        == {
            "kind",
            "reactor",
            "visible_creature",
            "self_alternative",
            "range_feet",
            "casting_source",
        },
        "trigger terms",
    )
    source = event["casting_source"]
    text = root.get("casting_time")
    require(
        isinstance(source, str)
        and source in r.proof[key]
        and isinstance(text, str)
        and text.startswith("Reaction,")
        and units.get(source) == "Casting Time: " + text,
        "unverified casting source",
    )
    roles = {
        "reaction_cost": "reaction_limit",
        "reaction_window": "reaction_timing",
        "reaction_activation": "reaction_trigger",
        "reaction_slot": "spell_slot_expenditure",
    }
    links = [
        edge
        for edge in graph.edges
        if edge["subject"] == key and str(edge.get("role", "")).startswith("reaction_")
    ]
    require(len(links) == len(roles), "competing reaction roles")
    for role, expected in roles.items():
        require(r.concept(key, role) == expected, role)
    window = r.mechanics(roles["reaction_window"])
    cost = r.mechanics(roles["reaction_cost"])
    require(
        canonical(window)
        == canonical(
            {"default": "immediately_after_trigger", "description_can_override": True}
        )
        and canonical(cost)
        == canonical(
            {"reset": "start_of_own_turn", "resume_interrupted_other_turn": True}
        )
        and canonical(r.mechanics(roles["reaction_activation"]))
        == canonical({"any_turn": True, "requires_trigger": True})
        and r.concept(roles["reaction_cost"], "context") == "turn",
        "reaction policy",
    )
    terms, modes = casting_terms(r, key)
    require(
        not modes
        and terms["level"] > 0
        and type(terms["price"]) is type(terms["turn_limit"]) is int
        and terms["price"] == terms["turn_limit"] == 1
        and r.mechanics(roles["reaction_slot"])["requires_slot_at_least_spell_level"]
        is True
        and r.mechanics("spell_one_slot_per_turn")["applies_to_slotless_casts"] is False
        and r.single(roles["reaction_slot"], "turn_limit") == "spell_one_slot_per_turn",
        "reaction resource scope",
    )
    limit = event["range_feet"]
    require(
        type(limit) is int
        and limit > 0
        and root.get("range") == f"{limit} feet"
        and type(event["self_alternative"]) is bool,
        "event range",
    )
    # Event payloads supply different creature references. Validate binding
    # availability here. The reviewed graph chooses which participants matter.
    available = {"damage_taken": ("recipient", "source"), "fall": ("subject",)}
    require(
        isinstance(event["kind"], str) and event["kind"] in available, "unknown event"
    )
    participants = available[event["kind"]]
    require(
        event["reactor"] in (*participants, "either")
        and event["visible_creature"] in participants,
        "unbound event participant",
    )
    require(
        not event["self_alternative"] or event["reactor"] == "either",
        "conflicting self exception",
    )
    return {
        "event": {k: v for k, v in event.items() if k != "casting_source"},
        "timing": window["default"],
        "refresh": cost["reset"],
        "price": terms["price"],
        "level": terms["level"],
        "turn_limit": terms["turn_limit"],
        "proof": r.proof,
        "edges": [list(edge) for edge in sorted(r.edges)],
        "casting_source": source,
    }


def discover_windows(graph, units):
    return {
        key: project_window(graph, key, units)
        for key, node in graph.nodes.items()
        if node.get("kind") == "Spell" and "reaction_event" in node
    }


def compile_windows(graph, meta, windows, revision):
    routes = []
    for key, window in sorted(windows.items()):
        step = {k: v for k, v in window.items() if k not in ("proof", "edges")}
        routes.append(
            {
                "id": key,
                "steps": [{"op": "reaction_eligibility", **step}],
                "proof": window["proof"],
                "edges": window["edges"],
            }
        )
    units = {
        i: graph.evidence[i]
        for row in routes
        for ids in row["proof"].values()
        for i in ids
    }
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": "reaction_eligibility",
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {"routes": routes},
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.reaction", "revision": revision},
        "review": meta["review"],
    }
    return {**body, "canonical_sha256": digest(canonical(body))}
