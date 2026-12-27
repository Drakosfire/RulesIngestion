"""Qualification controls for the shared candidate reader."""

from scripts.lifecycle_build import renamed
from semantic_lifting.candidates import (
    indexed as indexed,
    discover as discover,
    probe as probe,
)
from semantic_lifting.reviewed import canonical, require
from semantic_lifting.srd_program import Slice


def controls(g, meta, found):
    names = {k: f"opaque-{i}" for i, k in enumerate(found)}
    require(not names.keys() & set(names.values()), "alias collision")
    other = renamed(g, names)
    for alias in names.values():
        other.nodes[alias]["name"] = alias
    # Membership tables use display names as foreign keys. Rename the
    # matching cells too, leaving missing or incorrect cells unresolved.
    labels = {
        g.nodes[k]["name"]: alias for k, alias in names.items() if "name" in g.nodes[k]
    }
    for k, node in g.nodes.items():
        if "membership_roles" in node:
            col = node["columns"].index(node["identity_column"])
            for src, dst in zip(node["rows"], other.nodes[k]["rows"], strict=True):
                if src[col] in labels:
                    dst[col] = labels[src[col]]
    relabeled = discover(other, meta)
    require(relabeled.keys() == set(names.values()), "opaque inventory")
    omissions = 0
    for key, (routes, failures) in found.items():
        alt, errors = relabeled[names[key]]
        require(
            alt.keys() == routes.keys() and errors.keys() == failures.keys(),
            f"identity-dependent classification {key} {failures} {errors}",
        )
        for family, route in routes.items():
            require(
                canonical(renamed(Slice({}, route["steps"], {}), names).edges)
                == canonical(alt[family]["steps"]),
                "identity-dependent operation " + key,
            )
            # Remove each consumed ownership/entry connection in isolation.
            used = {
                (s, p, d)
                for s, p, d, _ in route["edges"]
                if s == key and p in {"has_rule", "deals_damage", "uses_concept"}
            }
            rejected = 0
            for s, p, d in sorted(used):
                minus = Slice(
                    g.nodes,
                    [
                        e
                        for e in g.edges
                        if (e["subject"], e["predicate"], e["object"]) != (s, p, d)
                    ],
                    g.evidence,
                )
                if family not in probe(indexed(minus), meta, key)[0]:
                    rejected += 1
            require(rejected > 0, "route survives all entry omissions " + key)
            omissions += rejected
    return len(relabeled), omissions
