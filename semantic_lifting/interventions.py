"""Compile one independently owned intervention per grant on the common action."""

from .common_program import SCHEMA
from .reviewed import canonical, digest, require


def compile_grant(g, root):
    node = g.nodes[root]
    roles = {}
    proof = {}
    for e in g.edges:
        if e["subject"] != root or e["predicate"] != "uses_concept":
            continue
        k = e["object"]
        role = e.get("role")
        require(
            role not in roles and k in g.nodes and g.links(k, "supported_by"),
            "unsupported or ambiguous role",
        )
        roles[role] = g.nodes[k].get("mechanics", {})
        proof[role] = [k, sorted(g.links(k, "supported_by")), roles[role]]
    require(
        set(roles)
        == set(node["roles"])
        == {"window", "limit", "adjustment", "pool", "miss", "critical"}
        and g.links(root, "supported_by"),
        "incomplete intervention",
    )
    require(
        proof["miss"][0] == "attack_natural_1"
        and proof["critical"][0] == "attack_natural_20",
        "attack contract",
    )
    for role, face, hits in (("miss", 1, False), ("critical", 20, True)):
        require(
            "attack_hit" in g.links(proof[role][0], "exception_to")
            and canonical(roles[role])
            == canonical(dict(critical=hits, hits=hits, natural_roll=face)),
            "inconsistent natural outcomes",
        )
    window = roles["window"]
    require(
        window.get("optional") is True
        and window == dict(test="attack", result="miss", owner="self", optional=True),
        "unavailable timing",
    )
    limit = roles["limit"]
    require(
        set(limit) == {"group", "per_attack"}
        and isinstance(limit["group"], str)
        and limit["group"].strip()
        and type(limit["per_attack"]) is int
        and limit["per_attack"] == 1,
        "unsupported limit",
    )
    cost = roles["pool"]
    require(
        isinstance(cost.get("key"), str)
        and cost["key"].strip()
        and type(cost.get("units")) is int
        and cost.get("units") == 1,
        "unknown payment",
    )
    adj = roles["adjustment"]
    value = adj.get("value")
    require(
        adj == dict(operation="add", to="roll_total", value=value),
        "unknown contribution",
    )
    if value == "paid_die":
        require(
            set(cost) == {"key", "units", "capacity", "sides"}
            and all(
                type(cost[k]) is int and 1 < cost[k] <= 100
                for k in ("sides", "capacity")
            ),
            "incomplete die",
        )
    else:
        require(
            type(value) is int and 0 < value <= 100 and set(cost) == {"key", "units"},
            "unsupported award",
        )
    port = dict(window=window, limit=limit, payment=cost, add=value)
    p = dict(
        schema=SCHEMA,
        ports=dict(intervention=port),
        proof=digest(canonical([root, proof])),
        held=[],
    )
    return dict(name=node["name"], program=p, digest=digest(canonical(p)))
