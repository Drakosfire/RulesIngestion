"""Bind the reviewed role choices to the single graph before compilation."""

from semantic_lifting.rank_training import facts
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def attach(g, spec, tracks):
    root = one((k for k, n in g.nodes.items() if "rank_policy" in n), "rank root")
    policy = g.nodes[root]["rank_policy"]
    require("training" not in policy, "previous training policy")
    policy["training"] = spec
    g.edges.extend(list(facts(g, root, tracks, spec, g.nodes.__getitem__)))
    return root
