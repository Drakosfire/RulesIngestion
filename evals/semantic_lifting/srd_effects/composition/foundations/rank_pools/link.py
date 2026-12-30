"""Attach the reviewed SRD pool roles. No per-class contribution list."""

from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def attach(g, role):
    root = one(
        [k for k, n in g.nodes.items() if "rank_policy" in n], "progression policy"
    )
    policy = role["policy"]
    rules = g.nodes[policy]["mechanics"]
    table = rules["table"]
    require(
        not any(e["predicate"].startswith("pool_") for e in g.edges), "existing policy"
    )
    tiers = g.nodes[table]["progression_witness"]["columns"][1:]
    edges = []

    def link(key, predicate, target, **fields):
        edges.append(
            dict(subject=key, predicate="pool_" + predicate, object=target, **fields)
        )

    link(root, "policy", policy)
    link(policy, "scope", role["scope"])
    link(policy, "schedule", table)
    for key in sorted(g.links(root, "rank_track")):
        label = g.nodes[key]["definition_witness"]["title"]
        track = one(g.links(key, "uses_progression"), "track")
        columns = g.nodes[track]["progression_witness"]["columns"]
        fields = [name for name in tiers if name in columns]
        groups = [name for name in role["divisors"] if label in rules[name]]
        if groups:
            feature = key + role["local_suffix"]
            link(
                key,
                "contributes",
                feature,
                group=one(groups, "pool group"),
                fields=fields,
            )
        elif key + role["separate_suffix"] in g.nodes:
            feature = key + role["separate_suffix"]
            link(key, "independent", feature)
        else:
            require(
                not fields and key + role["local_suffix"] not in g.nodes,
                "unowned fields",
            )
            link(key, "none", track)
            continue
        link(
            feature,
            "local_schedule",
            track,
            refs=sorted(g.links(feature, "supported_by")),
        )
    g.nodes[root]["rank_policy"]["pools"] = "weighted"
    g.nodes[policy]["pool_binding"] = {
        k: role[k] for k in ("divisors", "min", "fallback", "separate_feature")
    }
    g.edges.extend(edges)
