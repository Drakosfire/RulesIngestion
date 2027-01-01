"""Normalize reviewed Gold quantities. No display title or passage lookup."""

from semantic_lifting.reviewed import require, Slice
from semantic_lifting.owned_strikes import positive
from semantic_lifting.repeated_offers import Reader
from ..components.components import location


def quantity(terms, owner):
    if set(terms) == {"options", "owner"}:
        require(terms["owner"] == owner, "option owner")
        (option,) = terms["options"]
        require(isinstance(option, list) and len(set(option)) == 1, "different options")
        return option[0], positive(len(option))
    if set(terms) == {"multiattack"}:
        pair = terms["multiattack"]
        (key,) = [k for k in pair if k + "_count" in pair]
        require(len(pair) == 2, "additional terms")
        return pair[key], positive(pair[key + "_count"])
    require(set(terms) == {"attack", "count"}, "unknown quantity")
    return terms["attack"], positive(terms["count"])


def enrich(g, units, source, policy, review):
    nodes = g.nodes.copy()
    index = {
        location(w): key
        for key, n in nodes.items()
        for w in n.get("component_witnesses", [])
        if len(n["component_witnesses"]) == 1
    }
    extra = {}
    for pos, addition in review.items():
        k = index[pos]
        root = nodes[k]
        (w,) = root["component_witnesses"]
        owner = w["owner"]
        old = root.get("mechanics", {})
        require(
            (not old) != (not addition) and "sequence_review" not in root,
            "duplicate or absent terms",
        )
        info = old or addition
        child, count = quantity(info, owner)
        require(
            count > 1
            and child in g.links(k, "uses_concept")
            and policy["activation"] in g.links(k, "uses_concept"),
            "missing existing link",
        )
        nodes[k] = dict(root, sequence_source=source, mechanics=info)
        for role, target, terms in (
            ("child", child, dict(count=count)),
            ("permission", policy["permission"], {}),
            ("payment", policy["payment"], policy["cost"]),
            ("activation", policy["activation"], policy["terms"]),
        ):
            require((k, target) not in extra and target in nodes, "conflicting target")
            extra[k, target] = dict(
                subject=k,
                predicate="uses_concept",
                object=target,
                sequence_role=role,
                terms=terms,
            )
    edges = []
    for e in g.edges:
        if e["predicate"] == "uses_concept" and (e["subject"], e["object"]) in extra:
            require(set(e) == {"subject", "object", "predicate"}, "qualified link")
        else:
            edges.append(e)
    result = Slice(nodes, edges + [extra[k] for k in sorted(extra)], g.evidence)
    reader = Reader(result, units)
    for pos in review:
        key = index[pos]
        nodes[key]["sequence_review"] = reader.proof(key)[0]
    return result
