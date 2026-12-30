"""Connect each source to both an individual rule and an overview row."""

from semantic_lifting.reviewed import digest, canonical, require
from semantic_lifting.srd_program import one


def attach(g, spec):
    root = one([k for k, n in g.nodes.items() if "rank_policy" in n], "rank root")
    require("changes" not in g.nodes[root]["rank_policy"], "existing change policy")
    g.nodes[root]["rank_policy"]["changes"] = True
    for owner in sorted(
        e["subject"] for e in g.edges if e["predicate"] == "selection_limits"
    ):
        rule = owner + spec["rule_suffix"]
        summary = spec["summary_prefix"] + owner
        g.edges.append(
            dict(
                subject=owner,
                predicate=spec["predicate"],
                object=rule,
                summary=summary,
                witness=digest(
                    canonical([owner, rule, g.nodes[rule], summary, g.nodes[summary]])
                ),
            )
        )
    return root
