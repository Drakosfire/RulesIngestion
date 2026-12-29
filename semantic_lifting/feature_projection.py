"""Discover supported alternative actions. No rule from a label alone."""

from .reviewed import require
from .activated import compile_grant


def owners(graph, rule):
    links = graph.links(rule, "uses_concept")
    # A feature either links to its class or is granted by its progression.
    progression = {
        e["subject"]
        for e in graph.edges
        if e["predicate"] == "uses_concept"
        and e["object"] == rule
        and "rows" in graph.nodes[e["subject"]]
    }
    return links | {
        e["subject"]
        for e in graph.edges
        if e["predicate"] == "uses_concept"
        and e["object"] in progression
        and e.get("role") == "class_progression_context"
    }


def derive(g, native, binding, policy):
    """The reviewed equivalence identifies a feature, never a selected option."""
    node = g.nodes[native]
    m = node["mechanics"]
    rank = node["class_level"]
    require(type(rank) is int and 1 <= rank <= 20, "class rank")
    require(
        binding["class"] in owners(g, native) and g.links(native, "supported_by"),
        "unverified class grant",
    )
    require(binding["reference"] and binding["bodies"], "unreviewed edition")
    require("trigger" not in m, "trigger and scoped movement required")
    choices = m.get("choices")
    if choices is None:
        choices = m.get("grants")
        require(
            type(choices) is list and len(choices) == 1 and m.get("point_cost") == 0,
            "bundled consequences or payment",
        )
    require(choices and len(choices) == len(set(choices)), "ambiguous options")
    candidates = g.links(native, "uses_concept")
    grants, manual = {}, []
    for label in choices:
        actions = [
            k
            for k in candidates
            if g.nodes[k].get("label") == label and g.links(k, "supported_by")
        ]
        require(len(actions) == 1, "missing or ambiguous action")
        # The glossary owns the movement consequence. Follow its reverse edge.
        rules = [
            e["subject"]
            for e in g.edges
            if e["predicate"] == "uses_concept"
            and e["object"] == actions[0]
            and "movement_provokes_for_rest_of_turn"
            in g.nodes[e["subject"]].get("mechanics", {})
        ]
        if not rules:
            manual.append(label)
            continue
        require(len(rules) == 1, "ambiguous movement")
        key = native + "." + actions[0]
        roles = dict(activation=native, movement=rules[0], budget="bonus_action_grant")
        additions = {}
        if "choices" in m:
            option = key + ".selection"
            roles["selection"] = option
            additions[option] = dict(
                id=option, type="Rule", mechanics=dict(choice=label)
            )
        title = binding["title"] + " · " + label
        additions[key] = dict(
            id=key, type="Concept", kind="Action", name=title, roles=sorted(roles)
        )
        require(not additions.keys() & g.nodes.keys(), "duplicate projection")
        g.nodes.update(additions)
        for added in additions:
            for witness in sorted(g.links(native, "supported_by")):
                g.edges.append(
                    dict(subject=added, predicate="supported_by", object=witness)
                )
        for role, target in roles.items():
            g.edges.append(
                dict(subject=key, predicate="uses_concept", role=role, object=target)
            )
        grants[key] = compile_grant(g, key, policy)
    return grants, {
        k: dict(
            digest=v["digest"],
            source=dict(binding, minimum=rank),
            action=k.split(".")[-1],
            manual=manual,
        )
        for k, v in grants.items()
    }
