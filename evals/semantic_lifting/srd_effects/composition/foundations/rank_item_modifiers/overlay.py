"""Reviewed Gold changes. Bind roles to the owned passage and complete heading."""

from semantic_lifting.item_modifiers import signature
from semantic_lifting.reviewed import require, Slice


def enrich(g, units, reviewed):
    nodes = g.nodes.copy()
    edges = list(g.edges)
    for key, entry in sorted(reviewed.items()):
        require(key in nodes and "item_roles" not in nodes[key], "existing program")
        (header,) = [
            e
            for e in g.edges
            if e["subject"] == key and e["predicate"] == "item_requirement_evidence"
        ]
        body = entry["evidence"]
        require(
            g.links(key, "supported_by") == {header["evidence"], body}
            and body in units,
            "reviewed passage",
        )

        def link(role, target, **kw):
            require(target in nodes, "missing concept")
            return dict(
                subject=key,
                predicate="uses_concept",
                object=target,
                item_role=role,
                **kw,
            )

        new = [link("bond", header["object"])]
        for rel in entry["relationships"]:
            new.append(
                link(rel["role"], rel["target"], value=rel["value"], evidence=body)
            )
        # Replace a bare usage with its precise role. Preserve other relationships.
        for e in new:
            bare = {k: e[k] for k in ("subject", "predicate", "object")}
            if bare in edges:
                edges.remove(bare)
        edges.extend(new)
        nodes[key] = dict(
            nodes[key],
            item_roles=sorted(e["item_role"] for e in new),
            contribution_review=signature(g, key, new, units),
        )
    return Slice(nodes, edges, g.evidence)
