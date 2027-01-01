"""Project verified per-use choices onto existing same-owner child links."""

from semantic_lifting.reviewed import require, Slice
from semantic_lifting.repeated_offers import Reader, independent_choices
from ..components.components import location


def enrich(g, units, source, policy, review):
    nodes = g.nodes.copy()
    index = {
        location(w): key
        for key, n in nodes.items()
        if len(n.get("component_witnesses", [])) == 1
        for w in n["component_witnesses"]
    }
    extra = {}
    for pos, addition in review.items():
        k = index[pos]
        root = nodes[k]
        (w,) = root["component_witnesses"]
        old = root.get("mechanics", {})
        require(
            (not old) != (not addition) and "sequence_review" not in root,
            "duplicate or absent terms",
        )
        info = old or addition
        # The reader below proves the declared source and the printed owner.
        keys, _ = independent_choices(info, info.get("owner", w["owner"]))
        refs = set(g.links(k, "uses_concept"))
        require(
            set(keys) <= refs and policy["activation"] in refs, "missing references"
        )
        nodes[k] = dict(root, sequence_source=source, mechanics=info)
        for role, target, terms in [
            *(("choice", key, {}) for key in keys),
            ("permission", policy["permission"], {}),
            ("payment", policy["payment"], policy["cost"]),
            ("activation", policy["activation"], policy["terms"]),
        ]:
            require((k, target) not in extra and target in nodes, "conflicting target")
            extra[k, target] = dict(
                subject=k,
                predicate="uses_concept",
                object=target,
                sequence_role=role,
                terms=terms,
            )
    edges = []
    seen = set()
    for e in g.edges:
        pair = (e["subject"], e["object"])
        if e["predicate"] == "uses_concept" and pair in extra:
            require(
                pair not in seen and set(e) == {"subject", "object", "predicate"},
                "ambiguous reference",
            )
            seen.add(pair)
        else:
            edges.append(e)
    result = Slice(nodes, edges + [extra[k] for k in sorted(extra)], g.evidence)
    reader = Reader(result, units)
    for pos in review:
        key = index[pos]
        nodes[key]["sequence_review"] = reader.proof(key)[0]
    return result
