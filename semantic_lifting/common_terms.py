"""Read existing mechanical providers on a single graph. No catalog inputs."""

from semantic_lifting.candidates import indexed, discover
from semantic_lifting.srd_program import Slice
from semantic_lifting import (
    restoration,
    temporary,
    save_condition,
    touch_action,
    sense_grants,
    recipient,
    derived_ac,
    roll_grants,
    action_links,
    compose,
    contributions,
    areas,
    subscriptions,
)
from semantic_lifting.lifecycle import compile_effect
from semantic_lifting.reviewed import require, Review


def with_locations(graph):
    """Keep co-cited PDF locators only when every owner has verified text there."""
    from collections import defaultdict
    import re

    pages = defaultdict(set)
    owners = defaultdict(set)
    for e in graph.edges:
        if e["predicate"] != "supported_by":
            continue
        k = e["object"]
        if k in graph.evidence:
            pages[e["subject"]].add(graph.evidence[k]["pdf_page"])
        elif k.startswith("pdf:"):
            owners[k].add(e["subject"])
    refs = graph.evidence.copy()
    for locator, subjects in owners.items():
        m = re.fullmatch(r"pdf:[0-9a-f]{64}:([1-9][0-9]*):[0-9a-f]{64}", locator)
        if m and all(int(m[1]) in pages[k] for k in subjects):
            refs[locator] = dict(locator=locator, pdf_page=int(m[1]))
    return Slice(graph.nodes, graph.edges, refs)


def spell_view(graph):
    """Keep heading coordinates and actor eligibility outside effect terms.

    A definition heading is a locator. A candidate list cannot establish
    preparation. Both stay available to their readers on the original graph.
    """
    nodes = graph.nodes.copy()
    for k, node in graph.nodes.items():
        if node.get("kind") != "Spell" or "definition_witness" not in node:
            continue
        h = node["definition_witness"]
        require(
            isinstance(h, dict)
            and set(h) == {"family", "page", "source", "title", "x", "y"}
            and h["family"] == "spell"
            and type(h["page"]) is int
            and h["page"] > 0
            and all(type(h[c]) is int for c in ("x", "y"))
            and all(isinstance(h[c], str) and h[c] for c in ("source", "title")),
            "invalid spell heading",
        )
        nodes[k] = node.copy()
        del nodes[k]["definition_witness"]

    edges = []
    seen = set()
    index = indexed(graph)
    for edge in graph.edges:
        if edge["predicate"] != "candidate_from":
            edges.append(edge)
            continue
        key, table = edge["subject"], edge["object"]
        spell = nodes.get(key, {})
        owners = index.links(table, "class_list_for")
        require(
            set(edge) == {"subject", "predicate", "object"}
            and (key, table) not in seen
            and spell.get("kind") == "Spell"
            and len(owners) == 1
            and owners <= set(spell.get("classes", []))
            and type(spell.get("level")) is int
            and table in nodes
            and type(nodes[table].get("list_tier")) is int
            and nodes[table]["list_tier"] == spell.get("level"),
            "invalid spell candidate",
        )
        seen.add((key, table))
    result = []
    consumed = set()
    for edge in edges:
        pair = edge["subject"], edge["object"]
        if (
            pair in seen
            and edge["predicate"] == "uses_concept"
            and edge.get("role") == "spell_list_membership_preparation_not_asserted"
        ):
            require(
                pair not in consumed
                and set(edge) == {"subject", "predicate", "object", "role"},
                "overloaded membership",
            )
            consumed.add(pair)
        else:
            result.append(edge)
    require(seen == consumed, "missing membership")
    return Slice(nodes, result, graph.evidence)


def providers(graph, units):
    graph = spell_view(graph)
    # Only derive's audit envelope needs the identifying metadata.
    meta = dict(revision=1, ruleset="srd", review={})
    g = indexed(graph)
    found = temporary.extend(
        g, save_condition.extend(g, restoration.extend(g, discover(graph, meta)))
    )
    runtime = {}
    for k, (routes, _) in found.items():
        if routes:
            (runtime[k],) = routes.values()
            if "lifecycle" in routes:
                runtime[k]["lifecycle"] = compile_effect(g, meta, k, "audit")[
                    "decision"
                ]["lifecycle"]
    for provider in (touch_action, sense_grants, roll_grants, recipient, derived_ac):
        claims = provider.discover(g, found, units)
        require(not claims.keys() & runtime.keys(), "ambiguous runtime consequence")
        runtime.update(claims)
    outcomes = {}
    view = indexed(with_locations(graph))
    for k in found:
        owners = view.links(k, "has_rule")
        qualified = any("semantics" in view.nodes[owner] for owner in owners)
        attack = view.links(k, "uses_concept", "attack_effect")
        if not qualified and not attack:
            continue
        # Delivery and attack owners share the linked entry reader. Other
        # owners supply automatic, reaction and per-recipient choice terms.
        delivery = any(
            "delivery" in view.nodes[owner].get("semantics", {}) for owner in owners
        )
        lower = action_links.lower if attack or delivery else compose.lower
        if not attack and not delivery and contributions.applicable(view, owners):
            lower = contributions.lower
        if any(
            {"area_fields", "occurrence"} & view.nodes[o].get("semantics", {}).keys()
            for o in owners
        ):
            lower = areas.lower
        if any("linked_fields" in view.nodes[o].get("semantics", {}) for o in owners):
            lower = subscriptions.lower
        try:
            outcomes[k] = lower(view, k, units, components_only=True)
        except Review as exc:
            # A qualified owner cannot disappear behind a simpler claim.
            require(
                not qualified or k not in runtime,
                "unresolved owner " + k + ": " + str(exc),
            )
            found[k][1][lower.__module__] = str(exc)
    return runtime, outcomes, {k: row[1] for k, row in found.items()}
