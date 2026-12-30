"""Compile a second, independently timed group on a pinned selection program."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_skills import sole
from .reviewed import canonical, digest, require


def relationship(g, port, owner, rule):
    """Join the local change clause to its pool and progression column."""
    src = port["selection"]["sources"][owner]
    column = src["cantrips"]
    pool = sole(
        [
            e["subject"]
            for e in g.edges
            if e["predicate"] == "class_list_for"
            and e["object"] == owner
            and g.nodes[e["subject"]].get("list_tier") == 0
        ],
        "missing or ambiguous choice pool",
    )
    require(column and g.links(rule, "feature_evidence_for") == {owner}, "change owner")
    n = g.nodes[rule]
    m = n.get("mechanics")
    require(
        n.get("type") == "Rule"
        and type(n.get("class_level")) is int
        and n["class_level"] == 1
        and type(m) is dict,
        "change scope",
    )
    clock = sole(
        [m[k] for k in ("event", "replace_event", "replacement_trigger") if k in m],
        "change clock",
    )
    limit = sole(
        [
            m[k]
            for k in ("maximum_changes", "max_replacements", "maximum_replacements")
            if k in m
        ],
        "change limit",
    )
    advance = clock == "gain_" + owner + "_level"
    require(
        advance
        or clock == "finish_long_rest"
        and "long_rest" in g.links(rule, "uses_concept"),
        "change event",
    )
    require(type(limit) is int and limit == 1, "unsupported replacement count")

    # Some witnesses combine an initial grant and growth with replacement.
    # Reconcile both with the independent progression table.
    growth_keys = (
        "extra_" + owner + "_levels",
        "additional_cantrip_" + owner + "_levels",
    )
    require(
        m.keys()
        <= {
            "event",
            "replace_event",
            "replacement_trigger",
            "maximum_changes",
            "max_replacements",
            "maximum_replacements",
            "source",
            "eligible_list",
            "requires_another_cantrip",
            "list",
            "replace_source",
            "initial_count",
            "recommendations",
            "recommendations_required",
            *growth_keys,
        },
        "unhandled choice condition",
    )
    require(
        m.get("recommendations_required", False) is False
        and m.get("requires_another_cantrip", True) is True
        and m.get("list", owner.title()) == owner.title(),
        "choice restrictions",
    )
    pools = [m[k] for k in ("source", "eligible_list") if k in m]
    linked = {
        t
        for t in g.links(rule, "uses_concept")
        if g.nodes.get(t, {}).get("list_tier") == 0
    }
    require(
        len(pools) <= 1 and set(pools) | linked == {pool},
        "pool disagreement",
    )
    grant = m.get("replace_source")
    if "replace_source" in m:
        require(
            grant in g.links(rule, "uses_concept")
            and g.links(grant, "feature_evidence_for") == {owner},
            "source mismatch",
        )
    levels = [m[k] for k in growth_keys if k in m]
    if levels or "initial_count" in m:
        counts = [int(row[column]) for row in port["tracks"][owner]["rows"]]
        require(
            type(m.get("initial_count")) is int
            and m["initial_count"] == counts[0]
            and len(levels) == 1
            and type(levels[0]) is list
            and all(type(i) is int for i in levels[0])
            and levels[0]
            == [i for i, (a, b) in enumerate(zip(counts, counts[1:]), 2) if a != b]
            and all(b - a in (0, 1) for a, b in zip(counts, counts[1:])),
            "capacity disagreement",
        )
    proof = []
    for node in [rule, pool] + ([grant] if grant else []):
        refs = g.links(node, "supported_by")
        require(refs and refs <= g.evidence.keys(), "missing choice evidence")
        proof.append([g.nodes[node], sorted(refs)])
    return dict(
        subject=owner,
        predicate="selection_free_change",
        object=rule,
        pool=pool,
        column=column,
        witness=digest(canonical(proof)),
        event="advance" if advance else "refresh",
        limit="one",
    )


def policies(g, port, owners):
    edges = [e for e in g.edges if e["predicate"] == "selection_free_change"]
    require(
        owners
        and len(edges) == len(owners)
        and {e["subject"] for e in edges} == owners,
        "choice policy coverage",
    )
    rules = {}
    for e in edges:
        owner = e["subject"]
        require(
            e == relationship(g, port, owner, e["object"]), "choice policy mismatch"
        )
        rules[owner] = {k: e[k] for k in ("event", "limit")}
    return rules


def compile_free_changes(g):
    program = compile_ranks(g)
    port = program["ports"]["progression"]
    owners = {k for k, s in port["selection"]["sources"].items() if s["cantrips"]}
    rules = policies(g, port, owners)
    payload = dict(progression=digest(canonical(program)), rules=rules)
    links = sorted(
        (e for e in g.edges if e["predicate"] == "selection_free_change"),
        key=lambda e: e["subject"],
    )
    return dict(
        schema=SCHEMA,
        ports=dict(free_changes=payload),
        held=[],
        proof=digest(canonical(links)),
    )
