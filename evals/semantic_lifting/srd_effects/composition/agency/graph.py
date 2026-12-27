"""Only native owners carry reviewed facts. Every hold receives the same role treatment."""

from semantic_lifting.reviewed import require


def bind(g, key, facts, phases, combined):
    owners = g.links(key, "has_rule")
    for owner in sorted(owners):
        node = g.nodes[owner]
        m = node.setdefault("mechanics", {})
        for field, value in facts.get(owner, {}).items():
            require(
                g.links(owner, "supported_by") & g.evidence.keys(), "missing evidence"
            )
            require(m.setdefault(field, value) == value, "contradiction")
        if combined:
            node.setdefault("semantics", {}).update(
                reviewed_role="appearance", disclose=True
            )
        node.setdefault("semantics", {}).update(
            domain="interaction",
            owner_count=len(owners),
            linked_fields=sorted(m),
            agency=phases,
            combined=combined,
        )
