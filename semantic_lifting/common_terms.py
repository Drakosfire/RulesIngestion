"""Read existing mechanical providers on a single graph. No catalog inputs."""

from scripts.projection_probe import indexed, discover
from scripts.linked_transfer import with_locations
from semantic_lifting import (
    restoration,
    temporary,
    save_condition,
    touch_action,
    sense_grants,
    recipient,
    derived_ac,
    roll_grants,
    action_links,
    compose,
)
from semantic_lifting.lifecycle import compile_effect
from semantic_lifting.reviewed import require, Review


def providers(graph, units):
    # Only derive's audit envelope needs the identifying metadata.
    meta = dict(revision=1, ruleset="srd", review={})
    g = indexed(graph)
    found = temporary.extend(
        g, save_condition.extend(g, restoration.extend(g, discover(graph, meta)))
    )
    runtime = {}
    for k, (routes, _) in found.items():
        if routes:
            (runtime[k],) = routes.values()
            if "lifecycle" in routes:
                runtime[k]["lifecycle"] = compile_effect(g, meta, k, "audit")[
                    "decision"
                ]["lifecycle"]
    for provider in (touch_action, sense_grants, roll_grants, recipient, derived_ac):
        claims = provider.discover(g, found, units)
        require(not claims.keys() & runtime.keys(), "ambiguous runtime consequence")
        runtime.update(claims)
    linked = {}
    composed = {}
    view = indexed(with_locations(graph))
    for k in found:
        for target, lower in ((linked, action_links.lower), (composed, compose.lower)):
            try:
                target[k] = lower(view, k, units, components_only=True)
            except Review as exc:
                found[k][1][lower.__module__] = str(exc)
    return runtime, linked, composed, {k: row[1] for k, row in found.items()}
