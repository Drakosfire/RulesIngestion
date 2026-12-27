"""Attach missing facts to their cited owners, keeping the native claims intact."""

from semantic_lifting.reviewed import require


def bind(g, key, facts, phase):
    rules = g.links(key, "has_rule")
    for o in sorted(rules):
        node = g.nodes[o]
        patch = facts.get(o, {})
        if patch:
            require(
                g.links(o, "supported_by") & g.evidence.keys(), "missing local evidence"
            )
            m = node.setdefault("mechanics", {})
            require(not patch.keys() & m.keys(), "overwriting a native claim")
            m.update(patch)
        meta = node.setdefault("semantics", {})
        meta.update(
            domain="interaction",
            linked_fields=sorted(node.get("mechanics", {})),
            owner_count=len(rules),
            reviewed_role=phase,
        )
