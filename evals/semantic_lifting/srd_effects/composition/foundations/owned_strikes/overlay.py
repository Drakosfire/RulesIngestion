"""Attach explicitly reviewed values to physical occurrences. Never read prose here."""

from semantic_lifting.reviewed import Slice, require, canonical
from semantic_lifting.owned_strikes import Reader
from ..components.components import location


def terms(m, review):
    # Reuse native quantities wherever present. A supplement must agree.
    mode = review["mode"]

    def take(field):
        if field in m and field in review:
            require(
                canonical(m[field]) == canonical(review[field]), "conflicting field"
            )
        return m[field] if field in m else review[field]

    require(
        set(review) <= {"mode", "distances", "attack_bonus", "damage"}, "extra term"
    )
    if "ranges" in m:
        limits = m["ranges"]
    elif "range" in m:
        limits = {mode: [m["range"]] + ([m["long"]] if "long" in m else [])}
    else:
        limits = review["distances"]
    require(
        set(limits) == set(mode.split("+"))
        and limits == review.get("distances", limits),
        "distance conflict",
    )
    require("damage_event" not in m, "different occurrence")
    return dict(bonus=take("attack_bonus"), damage=take("damage"), distances=limits)


def enrich(g, units, rules, reviewed, source):
    nodes = g.nodes.copy()
    edges = []
    outgoing = {}
    index = {}
    for k, n in g.nodes.items():
        witnesses = n.get("component_witnesses", [])
        if len(witnesses) == 1:
            loc = location(witnesses[0])
            require(loc not in index, "ambiguous occurrence")
            index[loc] = k
    for loc, entry in sorted(reviewed.items()):
        k = index[loc]
        n = nodes[k]
        require(
            "strike_fields" not in n
            and n["component_witnesses"][0]["section"] == "Actions",
            "unavailable",
        )
        fields = terms(n.get("mechanics", {}), entry)
        nodes[k] = dict(n, strike_source=source, strike_fields=fields)
        roles = rules["roles"].copy()
        for mode, values in fields["distances"].items():
            roles[mode] = rules["modes"][mode]
            if len(values) > 1:
                roles["long"] = rules["long"]
        for role, target in roles.items():
            require(target in nodes and (k, target) not in outgoing, "ambiguous role")
            edge = dict(
                subject=k, predicate="uses_concept", object=target, strike_role=role
            )
            if role in rules["terms"]:
                edge["strike_term"] = rules["terms"][role]
            outgoing[k, target] = edge
    for e in g.edges:
        pair = e["subject"], e["object"]
        if e["predicate"] == "uses_concept" and pair in outgoing:
            require(
                set(e) == {"subject", "predicate", "object"}, "qualified relationship"
            )
            continue
        edges.append(e)
    edges.extend(outgoing.values())
    updated = Slice(nodes, edges, g.evidence)
    reader = Reader(updated, units)
    for loc in sorted(reviewed):
        key = index[loc]
        nodes[key]["strike_review"] = reader.proof(key)[0]
    return updated
