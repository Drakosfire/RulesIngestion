"""Attach SRD choices of evidence roles. No class registry or per-class formulas."""

from semantic_lifting.rank_growth import basis_values, source_values
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def attach(g, spec):
    root = one((k for k, n in g.nodes.items() if "rank_policy" in n), "rank root")
    policy = g.nodes[root]["rank_policy"]
    require("growth" not in policy, "previous growth policy")
    roles = spec["basis"]
    policy["growth"] = True
    basis, signature = basis_values(g, roles, g.nodes.__getitem__, spec["attribute"])
    for role, node in roles.items():
        g.edges.append(
            dict(
                subject=root,
                predicate="growth_basis",
                object=node,
                role=role,
                witness=signature,
                attribute=spec["attribute"],
            )
        )
    tracks = g.links(root, "rank_track")
    for key in sorted(tracks):
        core = one(g.links(key, "entry_traits"), "source traits")
        source = one(g.links(key, "entry_source"), "source entry")
        data, proof = source_values(
            g.nodes.__getitem__, key, core, source, spec["heading"], basis
        )
        g.edges.append(
            dict(
                subject=key,
                predicate="growth_terms",
                object=core,
                source=source,
                heading=spec["heading"],
                witness=proof,
                **data,
            )
        )
    return root
