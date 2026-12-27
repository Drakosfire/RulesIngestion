"""Discover interactions before loading the comparison inventory or programs."""

from collections import defaultdict
from functools import lru_cache

from semantic_lifting import action_factory, attacks
from semantic_lifting.derive import derive
from semantic_lifting.lifecycle import compile_effect
from semantic_lifting.reviewed import Review, require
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
