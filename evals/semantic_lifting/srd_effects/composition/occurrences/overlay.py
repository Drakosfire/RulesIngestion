"""Enrich native Gold owners. The compiler never sees the overlay or its keys."""

from semantic_lifting.candidates import indexed
from semantic_lifting.reviewed import require


def apply(graph, patch):
    view = indexed(graph)
    for owner, record in patch.items():
        require(set(record) == {"sources", "role", "facts", "links"}, "claim fields")
        sources = set(record["sources"])
        require(
            sources
            and sources <= view.links(owner, "supported_by")
            and sources <= graph.evidence.keys(),
            "missing support " + owner,
        )
        node = graph.nodes[owner]
        require(
            node.get("type") == "Rule"
            and len(
                [
                    e
                    for e in graph.edges
                    if e["object"] == owner and e["predicate"] == "has_rule"
                ]
            )
            == 1,
            "ownership",
        )
        m = node.setdefault("mechanics", {})
        s = node["semantics"]
        require(
            m.keys().isdisjoint(record["facts"])
            and not {"occurrence", "area_fields"} & s.keys(),
            "overwrite",
        )
        m.update(record["facts"])
        s["occurrence"] = record["role"]
        s["area_fields"] = sorted(m)
        for role, target in record["links"].items():
            require(
                target in graph.nodes and not view.links(owner, "uses_concept", role),
                "conflicting link",
            )
            graph.edges.append(
                dict(subject=owner, predicate="uses_concept", object=target, role=role)
            )
