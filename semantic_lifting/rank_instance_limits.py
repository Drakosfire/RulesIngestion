"""Join witnessed recipient terms to independently sourced instance limits."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_collections import occurrence, positive, proof
from .rank_qualification import compile_qualification
from .rank_skills import sole
from .reviewed import canonical, digest, require


def witness(g, units, base, changes):
    keys = {base["object"], base["subject"]} | {e["subject"] for e in changes}
    refs = sorted({r for k in keys for r in g.links(k, "supported_by")})
    require(all(r in units for r in refs), "missing capacity evidence")
    return digest(
        canonical(
            [
                base,
                sorted(changes, key=canonical),
                proof(g, keys),
                [[r, digest(units[r].encode())] for r in refs],
            ]
        )
    )


def term(g, key, field):
    values = g.nodes[key].get("mechanics", {})
    require(isinstance(field, str) and field in values, "missing capacity term")
    return positive(values[field])


def lower(g, units, ranks, recipients):
    base = sole(
        [e for e in g.edges if e["predicate"] == "instance_limits"], "limit declaration"
    )
    changes = [e for e in g.edges if e["predicate"] == "instance_limit_override"]
    rule, root = base["subject"], base["object"]
    require(
        set(base)
        == {"subject", "predicate", "object", "total", "per_definition", "witness"}
        and base["total"] != base["per_definition"]
        and root in g.links(rule, "uses_concept")
        and {
            e["object"]
            for e in g.edges
            if e["predicate"] == "item_requirement_evidence"
        }
        == {root}
        and base["witness"]
        == witness(
            g, units, {k: v for k, v in base.items() if k != "witness"}, changes
        ),
        "limit authority",
    )
    total = term(g, rule, base["total"])
    copies = term(g, rule, base["per_definition"])
    require(copies <= total, "incompatible capacities")
    overrides = []
    branches = ranks["branches"]
    for e in sorted(changes, key=canonical):
        key = e["subject"]
        require(
            set(e) == {"subject", "predicate", "object", "total"}
            and e["object"] == rule,
            "unbound override",
        )
        event = sole(
            [
                x
                for x in g.edges
                if x["subject"] == key and x["predicate"] == "feature_evidence_for"
            ],
            "override occurrence",
        )
        owner = event["object"]
        track = sole(
            [t for t, b in branches.items() if owner in b["branches"]],
            "override branch",
        )
        require(
            owner in g.links(key, "uses_concept")
            and event["anchor"] in branches[track]["definitions"],
            "override origin",
        )
        earned = occurrence(g, ranks, track, key, owner)
        value = term(g, key, e["total"])
        require(value > total, "expected a capacity increase")
        overrides.append(
            dict(
                source=key,
                track=track,
                branch=owner,
                anchor=earned["anchor"],
                rank=earned["rank"],
                total=value,
            )
        )
    # Multiple simultaneous substitutions need an explicit precedence rule.
    require(len(overrides) <= 1, "competing substitutions")
    bindings = {
        k: r["evidence"]
        for k, r in recipients.items()
        if r["state"] in ("restricted", "required")
    }
    require(bindings, "no eligible definitions")
    return dict(
        op="instance_limits",
        source=rule,
        domain=root,
        total=total,
        per_definition=copies,
        overrides=overrides,
        bindings=bindings,
    )


def compile_limits(g, units):
    ranks = compile_ranks(g)
    recipients = compile_qualification(g, units)
    port = lower(
        g,
        units,
        ranks["ports"]["progression"],
        recipients["ports"]["recipient_requirements"]["routes"],
    )
    pins = dict(
        progression=digest(canonical(ranks)), recipients=digest(canonical(recipients))
    )
    port["inputs"] = pins
    return dict(
        schema=SCHEMA,
        held=[],
        ports=dict(instance_limits=port),
        proof=digest(
            canonical(
                [
                    port,
                    sole(
                        [
                            e["witness"]
                            for e in g.edges
                            if e["predicate"] == "instance_limits"
                        ],
                        "authority",
                    ),
                ]
            )
        ),
    )
