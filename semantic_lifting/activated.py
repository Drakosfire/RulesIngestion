"""Lower self grants into the action and economy contracts. No actor dispatch."""

from .common_program import SCHEMA
from .reviewed import canonical, digest, require


def compile_grant(g, root, policy):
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
            "unverified role",
        )
        roles[role] = g.nodes[k].get("mechanics", {})
        proof[role] = [k, sorted(g.links(k, "supported_by")), roles[role]]
    require(
        set(roles) == set(node["roles"])
        and g.links(root, "supported_by")
        and "activation" in roles,
        "incomplete activation",
    )
    a = roles["activation"]
    require("trigger" not in a, "needs triggering action and scoped movement")
    required = {"activation", "movement", "budget"}
    if "choices" in a:
        required.add("selection")
        require(
            canonical(a)
            == canonical(
                dict(
                    action="Bonus Action",
                    choices=a["choices"],
                    max_choices=1,
                    requires_own_turn=True,
                )
            )
            and roles.get("selection") == {"choice": "Disengage"}
            and isinstance(a["choices"], list)
            and a["choices"].count("Disengage") == 1,
            "select a single action",
        )
        cost = 0
    else:
        cost = a.get("point_cost")
        require(
            type(cost) is int
            and cost in (0, 1)
            and a == dict(action="Bonus Action", grants=["Disengage"], point_cost=cost),
            "unsupported bundled grant or payment",
        )
    key = proof["activation"][0]
    if g.nodes[key].get("type") != "Rule":
        require(
            "action_disengage" in g.links(key, "uses_concept"),
            "missing native permission",
        )
    require(
        roles.get("budget", {}).get("requires_explicit_grant") is True
        and proof["budget"][0] == "bonus_action_grant",
        "missing budget",
    )
    require(
        roles.get("movement", {}).get("movement_provokes_for_rest_of_turn") is False
        and len(roles["movement"]) == 1
        and "action_disengage" in g.links(proof["movement"][0], "uses_concept"),
        "missing movement semantics",
    )
    effects = [dict(kind="nonprovoking", until="turn_end")]
    port = dict(effects=effects, budget="bonus")
    pools = policy["ports"]["economy"]["pools"]
    require(
        pools["bonus"]["label"] == a["action"] and pools["bonus"]["window"] == "own",
        "wrong budget",
    )
    if cost:
        required.update(["modifier", "defense", "pool"])
        die = roles.get("pool", {})
        require(
            set(die) == {"capacity", "key", "units", "sides"}
            and all(
                type(die[k]) is int and 1 <= die[k] <= 100
                for k in ["capacity", "units", "sides"]
            )
            and die["units"] == cost
            and die["sides"] >= 2,
            "invalid die",
        )
        matches = [
            k
            for k, p in pools.items()
            if p["label"].lower() == die["key"]
            and p["units"] == die["capacity"]
            and p.get("requires")
        ]
        require(len(matches) == 1, "unknown resource")
        mod = roles.get("modifier", {})
        require(
            mod
            == dict(
                field="armor_class",
                operation="add",
                value="paid_die",
                until="next_start",
            )
            and proof.get("defense", [None])[0] == mod["field"],
            "unbound modifier",
        )
        port.update(
            payment=dict(**die, pool=matches[0], feature=pools[matches[0]]["requires"])
        )
        effects.append(dict(kind="armor", until=mod["until"], value=mod["value"]))
    require(set(roles) == required, "unknown obligation")
    program = dict(
        schema=SCHEMA,
        ports=dict(activate=port),
        proof=digest(canonical([root, proof, policy["proof"]])),
        held=[],
    )
    return dict(name=node["name"], program=program, digest=digest(canonical(program)))
