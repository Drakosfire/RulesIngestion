"""SRD field roles. The values and the branch occurrence live in reviewed Gold."""

from semantic_lifting.rank_instance_limits import witness
from semantic_lifting.rank_skills import sole
from semantic_lifting.reviewed import require


def settle(g, units):
    root = sole(
        list(
            {
                e["object"]
                for e in g.edges
                if e["predicate"] == "item_requirement_evidence"
            }
        ),
        "single header domain",
    )
    rule = sole(
        [
            k
            for k, n in g.nodes.items()
            if "maximum_copies_per_item" in n.get("mechanics", {})
            and root in g.links(k, "uses_concept")
        ],
        "base rule",
    )
    base = dict(
        subject=rule,
        predicate="instance_limits",
        object=root,
        total="maximum_items",
        per_definition="maximum_copies_per_item",
    )
    changes = [
        dict(
            subject=k,
            predicate="instance_limit_override",
            object=rule,
            total="maximum_magic_items",
        )
        for k, n in sorted(g.nodes.items())
        if "maximum_magic_items" in n.get("mechanics", {})
    ]
    require(len(changes) == 1, "review additional capacity evidence")
    base["witness"] = witness(g, units, base, changes)
    rows = [base, *changes]
    g.edges.extend(rows)
    return rows
