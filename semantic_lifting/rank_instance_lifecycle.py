"""Compile focused intervals and independent exits for an instance relationship."""

from .common_program import SCHEMA
from .rank_collections import positive, proof
from .rank_instance_limits import compile_limits
from .rank_skills import sole
from .reviewed import canonical, digest, require

# The adapter binds the fields. The contract validates type and cardinality.
FIELDS = {
    "interval": {"duration", "minimum"},
    "interrupt": {"events"},
    "begin": {"fail_on_interrupt", "distinct", "contact", "exclusive"},
    "inspect": {"reveals_block"},
    "release": {"blocked", "focused"},
    "terminate": {"distance", "hours", "death", "prerequisite"},
    "replace": {"event"},
    "block": set(),
}


def witness(g, units, terms):
    owners = {r[k] for r in terms for k in ("subject", "object")}
    refs = sorted({v for k in owners for v in g.links(k, "supported_by")})
    require(all(v in units for v in refs), "missing interval evidence")
    origins = sorted((k, sorted(g.links(k, "located_by"))) for k in owners)
    return digest(
        canonical(
            [
                sorted(terms, key=canonical),
                proof(g, owners),
                origins,
                [[v, digest(units[v].encode())] for v in refs],
            ]
        )
    )


def lower(g, units, domain):
    policy = sole(
        [e for e in g.edges if e["predicate"] == "instance_lifecycle"],
        "interval policy",
    )
    terms = [e for e in g.edges if e["predicate"] == "instance_term"]
    require(
        set(policy) == {"subject", "predicate", "object", "witness"}
        and policy["subject"] == domain
        and policy["witness"] == witness(g, units, terms),
        "interval authority",
    )
    clock = policy["object"]
    require(
        len(terms) == len(FIELDS) and {e["role"] for e in terms} == FIELDS.keys(),
        "interval roles",
    )
    keys = {e["role"]: e["subject"] for e in terms}
    require(
        len(set(keys.values())) == len(keys)
        and not {domain, clock} & set(keys.values())
        and clock != domain,
        "conflicting roles",
    )
    links = dict(
        interval=clock,
        interrupt=clock,
        begin=domain,
        inspect=clock,
        release=domain,
        terminate=domain,
        replace=domain,
        block=keys["release"],
    )
    values = {}
    for e in terms:
        role, key = e["role"], e["subject"]
        require(
            set(e) == {"subject", "predicate", "object", "role", "fields"}
            and e["object"] == links[role]
            and e["object"] in g.links(key, "uses_concept"),
            "wrong term owner",
        )
        fields = e["fields"]
        data = g.nodes[key].get("mechanics", {})
        require(
            set(fields) == FIELDS[role]
            and len(set(fields.values())) == len(fields)
            and all(name in data for name in fields.values()),
            "interval fields",
        )
        values[role] = {out: data[name] for out, name in fields.items()}
    require(
        {clock, keys["inspect"]} <= g.links(keys["begin"], "uses_concept")
        and {clock, keys["begin"]} <= g.links(keys["release"], "uses_concept")
        and {keys["release"], keys["replace"]}
        <= g.links(keys["terminate"], "uses_concept")
        and keys["terminate"] in g.links(keys["replace"], "uses_concept"),
        "interval join",
    )
    begin = values["begin"]
    end = values["terminate"]
    events = values["interrupt"]["events"]
    replacement = values["replace"]["event"]
    require(
        type(events) is list
        and events
        and all(type(x) is str and x.strip() for x in events)
        and len(events) == len(set(events))
        and isinstance(replacement, str)
        and replacement.strip(),
        "event vocabulary",
    )
    require(
        all(
            flag is True
            for flag in [
                *begin.values(),
                *values["release"].values(),
                end["death"],
                end["prerequisite"],
            ]
        )
        and values["inspect"]["reveals_block"] is False,
        "unsupported interval controls",
    )
    return dict(
        op="instance_lifecycle",
        domain=domain,
        sources=keys,
        clock=clock,
        interval=dict(
            minutes=positive(values["interval"]["duration"]),
            minimum_start=positive(values["interval"]["minimum"]),
            interruptions=sorted(events),
        ),
        begin=begin,
        inspect=values["inspect"],
        end=dict(
            death=end["death"],
            prerequisite=end["prerequisite"],
            replacement=replacement,
            separation=dict(
                over_feet=positive(end["distance"]),
                at_least_minutes=positive(end["hours"]) * 60,
            ),
            release=values["release"],
        ),
    )


def compile_lifecycle(g, units):
    limits = compile_limits(g, units)
    scope = limits["ports"]["instance_limits"]
    port = lower(g, units, scope["domain"])
    port["capacity"] = digest(canonical(limits))
    port["bindings"] = scope["bindings"]
    seal = sole(
        [e["witness"] for e in g.edges if e["predicate"] == "instance_lifecycle"],
        "interval evidence",
    )
    return dict(
        schema=SCHEMA,
        held=[],
        ports=dict(instance_lifecycle=port),
        proof=digest(canonical([port, seal])),
    )
