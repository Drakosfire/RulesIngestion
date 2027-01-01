"""Compose reviewed, ordered damage facts without interpreting attack names."""

from semantic_lifting.reviewed import canonical, require
from ..owned_strikes.overlay import enrich


def native_terms(node, entry):
    m = node.get("mechanics", {})
    require(set(m) <= {"hit", "damage", "range_ft", "attack_bonus"}, "unconsumed facts")
    require(not ("damage" in m and "hit" in m), "duplicate damage")
    claims = dict(entry)
    if "range_ft" in m:
        limits = {"ranged": m["range_ft"]}
        require(
            claims["mode"] == "ranged"
            and canonical(claims.get("distances", limits)) == canonical(limits),
            "range conflict",
        )
        claims["distances"] = limits
    if "hit" in m:
        hit = m["hit"]
        require(
            set(hit) == {"damage"} and isinstance(hit["damage"], list), "qualified hit"
        )
        parts = []
        for part in hit["damage"]:
            require(set(part) == {"type", "dice", "fixed"}, "qualified component")
            parts.append(
                dict(
                    type=part["type"],
                    amount=part["fixed"],
                    dice=part["dice"].replace(" ", "")
                    if part["dice"] is not None
                    else None,
                )
            )
        require(
            canonical(claims.get("damage", parts)) == canonical(parts), "hit conflict"
        )
        claims["damage"] = parts
    return claims


def apply(g, units, decisions, roles, entries, source, revisions):
    nodes = g.nodes.copy()
    claims = {}
    require(revisions.keys() <= entries.keys(), "unbound revision")
    for loc, entry in entries.items():
        decision = decisions[loc]
        key = decision["key"]
        n = nodes[key]
        (w,) = n["component_witnesses"]
        require(
            w["owner"] == decision["owner"]
            and w["section"] == "Actions"
            and "(" not in w["title"]
            and decision["context"] == "two_parts",
            "qualified or ambiguous action",
        )
        if loc in revisions:
            edit = revisions[loc]
            prior = n["mechanics"]["damage"]
            values = {part["type"]: part["amount"] for part in entry["damage"]}
            require(
                g.links(key, "supported_by") == {edit["source"]}
                and len(values) == len(entry["damage"])
                and canonical(prior) == canonical(edit["before"]) == canonical(values)
                and "prior_damage" not in n,
                "unverified correction",
            )
            n = nodes[key] = dict(
                n,
                prior_damage=prior,
                mechanics=dict(n["mechanics"], damage=entry["damage"]),
            )
        claims[loc] = native_terms(n, entry)
    return enrich(type(g)(nodes, g.edges, g.evidence), units, roles, claims, source)
