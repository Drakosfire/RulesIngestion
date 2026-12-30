"""Add independently reviewed account paths to the joined advancement graph."""

from semantic_lifting.rank_allowances import bind
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def attach(g, roles, tracks):
    root = one((k for k, n in g.nodes.items() if "rank_policy" in n), "rank root")
    spec = g.nodes[root]["rank_policy"].setdefault("allowances", {})
    require(not spec.keys() & roles.keys(), "duplicate grant")
    for k, path in sorted(roles.items()):
        g.edges.append(bind(g, tracks, k, path, g.nodes.__getitem__))
        spec[k] = path
    return root
