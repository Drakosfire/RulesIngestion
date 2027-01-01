"""Require an explicit quantity on each pre-existing child relationship."""

from collections import Counter
from semantic_lifting.reviewed import Slice, require
from semantic_lifting.repeated_offers import Reader
from semantic_lifting.owned_strikes import positive


def enrich(graph, units, source, policy, table, reviews):
    nodes = graph.nodes.copy()
    links = {}
    parents = set()
    for pos, quotas in reviews.items():
        row = table[pos]
        key, owner = row["key"], row["owner"]
        node = nodes[key]
        require(
            key not in parents and "sequence_review" not in node and not row["replace"],
            "already bound or qualified",
        )
        parents.add(key)
        require(set(quotas) == set(row["children"]) and len(quotas) > 1, "children")
        uses = [
            child for child in sorted(quotas) for _ in range(positive(quotas[child]))
        ]
        terms = node.get("mechanics", dict(owner=owner, options=[uses]))
        require(
            set(terms) == {"owner", "options"}
            and terms["owner"] == owner
            and len(terms["options"]) == 1
            and Counter(terms["options"][0]) == quotas,
            "different source quantities",
        )
        nodes[key] = dict(
            node, mechanics=dict(terms, order="any"), sequence_source=source
        )
        for role, target, body in [
            *(("choice", child, {"count": n}) for child, n in sorted(quotas.items())),
            ("activation", policy["activation"], policy["terms"]),
            ("payment", policy["payment"], policy["cost"]),
            ("permission", policy["permission"], {}),
        ]:
            require(target in nodes and (key, target) not in links, "conflicting link")
            links[key, target] = dict(
                subject=key,
                predicate="uses_concept",
                object=target,
                sequence_role=role,
                terms=body,
            )
    edges = []
    needed = {
        pair
        for pair, e in links.items()
        if e["sequence_role"] in {"choice", "activation"}
    }
    for e in graph.edges:
        pair = e["subject"], e["object"]
        if e["predicate"] == "uses_concept" and pair in links:
            require(
                pair in needed and set(e) == {"subject", "object", "predicate"},
                "ambiguous link",
            )
            needed.remove(pair)
        else:
            edges.append(e)
    require(not needed, "missing child or activation")
    result = Slice(nodes, edges + [links[k] for k in sorted(links)], graph.evidence)
    reader = Reader(result, units)
    for key in sorted(parents):
        nodes[key]["sequence_review"] = reader.proof(key)[0]
    return result
