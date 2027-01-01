"""Bind a uniform resource to its owning schedule and witnessed recovery events."""

import re

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_collections import proof
from .rank_skills import sole
from .reviewed import canonical, digest, require


def derive(g, ranks):
    domain = ranks["pools"]["independent"]
    links = [e for e in g.edges if e["predicate"] == "pool_independent"]
    require(
        domain
        and len(links) == len(domain)
        and {e["subject"] for e in links} == domain.keys(),
        "independent coverage",
    )
    accounts = {}
    keys = set()
    resources = set()
    for edge in links:
        owner, source = edge["subject"], edge["object"]
        track = ranks["tracks"][owner]["table"]
        lane = domain[owner]
        terms = g.nodes[source].get("mechanics", {})
        origin = sole(
            [
                e
                for e in g.edges
                if e["subject"] == source and e["predicate"] == "feature_evidence_for"
            ],
            "resource origin",
        )
        require(
            origin["object"] == owner
            and type(origin["rank"]) is int
            and origin["rank"] == 1
            and g.links(source, "pool_local_schedule") == {track}
            and terms.get("casts_at_slot_level") is True
            and terms.get("slot_count_column") == lane["count"]
            and terms.get("common_level_column") == lane["tier"],
            "account schedule",
        )
        resource = terms.get("resource")
        events = terms.get("refresh")
        require(
            isinstance(resource, str)
            and re.fullmatch(r"[a-z][a-z0-9_]{0,47}", resource)
            and resource not in resources,
            "ambiguous resource",
        )
        require(
            terms.get("restores_all_expended") is True
            and isinstance(events, list)
            and events
            and all(isinstance(e, str) and e.strip() == e and e for e in events)
            and len(set(events)) == len(events),
            "recovery",
        )
        resources.add(resource)
        accounts[owner] = dict(resource=resource, recover=dict.fromkeys(events, "full"))
        keys.update((owner, source, track))
    return accounts, keys


def compile_accounts(g):
    prior = compile_ranks(g)
    accounts, keys = derive(g, prior["ports"]["progression"])
    port = dict(progression=digest(canonical(prior)), independent=accounts)
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(g, keys), port])),
        ports=dict(ranked_accounts=port),
    )
