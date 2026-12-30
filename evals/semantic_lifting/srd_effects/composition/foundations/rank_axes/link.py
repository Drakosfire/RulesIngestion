"""Reviewed SRD axis mapping. Class identities come from the verified source index."""

from semantic_lifting.reviewed import require


def attach(g, spec):
    root = spec["root"]
    require(
        "rank_policy" not in g.nodes[root] and spec["aggregate"] == "sum",
        "duplicate or unknown policy",
    )
    sources = sorted(
        k
        for k, n in g.nodes.items()
        if n.get("definition_witness", {}).get("family") == "class"
    )
    require(
        sources
        and set(spec["rules"])
        == {
            "aggregate",
            "threshold",
            "bonus",
            "inclusive",
            "local",
            "acquisition",
            "update",
        },
        "unsupported basis",
    )
    for role, key in spec["rules"].items():
        require(key in g.nodes, "missing basis")
        g.edges.append(
            dict(subject=root, predicate="rank_basis", role=role, object=key)
        )
    for key in sources:
        g.edges.append(dict(subject=root, predicate="rank_track", object=key))
    g.nodes[root]["rank_policy"] = dict(
        aggregate=spec["aggregate"], columns=spec["columns"], count=len(sources)
    )
