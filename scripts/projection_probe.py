"""Discover interactions before loading the comparison inventory or programs."""

from collections import defaultdict
from functools import lru_cache

from scripts.lifecycle_build import renamed
from semantic_lifting import action_factory, attacks
from semantic_lifting.derive import derive
from semantic_lifting.lifecycle import compile_effect
from semantic_lifting.reviewed import Review, canonical, require
from semantic_lifting.srd_program import Slice


def indexed(g):
    # Narrow the existing lookup to one subject. Keep complete edges for derive.
    buckets = defaultdict(list)
    for edge in g.edges:
        buckets[edge["subject"]].append(edge)

    @lru_cache(None)
    def links(subject, predicate, role=None):
        return frozenset(
            Slice({}, buckets[subject], {}).links(subject, predicate, role)
        )

    view = Slice(g.nodes, g.edges, g.evidence)
    view.links = links
    return view


def probe(g, meta, key):
    failures, routes = {}, {}

    def attempt(label, fn, *args):
        try:
            return fn(*args)
        except Review as exc:
            failures[label] = str(exc)
            return None

    for family, fn in (("attack", attacks.lower), ("damage", action_factory.lower)):
        result = attempt(family, fn, g, key)
        if result:
            routes[family] = result
    initial = derive(g, meta, key, "audit")["decision"]["routes"]
    holds = sorted({r["hold"] for r in initial if r["hold"] is not None})
    if holds:
        failures["initial"] = " / ".join(holds)
    else:
        effect = attempt("effect", compile_effect, g, meta, key, "audit")
        if effect:
            life = effect["decision"]["lifecycle"]
            result = attempt("selection", action_factory.lower, g, key, life)
            if result:
                routes["lifecycle"] = result
    require(len(routes) <= 1, "competing interactions need review")
    return routes, failures


def discover(graph, meta):
    g = indexed(graph)
    return {
        key: probe(g, meta, key)
        for key, n in sorted(g.nodes.items())
        if n.get("kind") == "Spell"
    }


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
