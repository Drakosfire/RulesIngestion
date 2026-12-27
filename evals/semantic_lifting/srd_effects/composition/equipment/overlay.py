"""Bind native equipment via the table schema. No weapon registry."""

from semantic_lifting.reviewed import require


def apply(g, plan, arms, transfer):
    root = plan["root"]
    links = dict(plan["roles"])
    first = arms[0]
    for role, obj in first["links"].items():
        if role.startswith(("unarmed_", "attack_")) or role in (
            "turn_rider",
            "progression",
            "miss",
            "critical",
            "critical_damage",
            "range",
        ):
            links[role] = obj
    fields = {"category", "damage", "properties", "mastery", "cost", "weight", "name"}
    weapons = sorted(
        k
        for k, n in g.nodes.items()
        if fields <= n.keys() and (transfer or n["name"] in plan["controls"])
    )
    require(
        len(weapons) == (38 if transfer else len(plan["controls"])), "weapon inventory"
    )
    links.update({f"item_{i}": key for i, key in enumerate(weapons)})
    owners = [a["id"] for a in arms]
    g.edges[:] = [
        e
        for e in g.edges
        if not (e["subject"] in owners and e.get("role", "").startswith("weapon_"))
    ]
    g.nodes[root]["kind"] = "Action"
    for owner in [root, *owners]:
        for role, target in (
            links if owner == root else {"recipient_loadout": root}
        ).items():
            g.edges.append(
                dict(subject=owner, predicate="uses_concept", object=target, role=role)
            )
        g.nodes[owner]["roles"] = sorted(
            e["role"]
            for e in g.edges
            if e["subject"] == owner and e["predicate"] == "uses_concept"
        )
