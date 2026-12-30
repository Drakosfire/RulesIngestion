"""Link reviewed funding operands to the same graph's progression program.

The installed grant profile remains the source of route, account and effect
identity. Rank facts change quantities only. They never confer authority.
"""

from .capabilities import REL, profile
from .progression import compile_ranks
from .reviewed import canonical, digest, require


def binding(g, port, edge, funding):
    source, terms = edge["subject"], edge["terms"]
    if not ("stock" in terms or "stockLink" in terms):
        return None
    require(not ("stock" in terms and "stockLink" in terms), "two quantity sources")
    rule = g.nodes[source]["mechanics"]
    field = terms.get("stock")
    stock = rule.get(field)
    lanes = funding["choices"]
    if stock == "proficiency_bonus":
        pool = source
        basis = "bonus"
        aggregate = [
            e["object"]
            for e in g.edges
            if e["predicate"] == "rank_basis" and e["role"] == "bonus"
        ]
        require(
            len(aggregate) == 1
            and aggregate[0] in g.links(source, "uses_concept")
            and stock in g.links(source, "uses_concept")
            and stock in g.links("proficiency_table", "uses_concept"),
            "unwitnessed bonus",
        )
        bands = g.nodes["proficiency_table"]["mechanics"]["bands"]
        previous = 0
        for band in bands:
            high = band["max_level_or_cr"]
            require(
                type(high) is int and high > previous and type(band["bonus"]) is int,
                "band order",
            )
            for row in port["levels"][previous:high]:
                require(row["bonus"] == band["bonus"], "bonus disagreement")
            previous = high
        require(previous >= len(port["levels"]), "short progression")
        first = port["levels"][0]["bonus"]
    else:
        basis = "limit"
        pool = g.concept(source, terms["stockLink"]) if not field else source
        limit = port["allowances"].get(pool)
        require(limit and limit["rank"] == 1, "unbound initial capacity")
        owner = limit["owner"]
        track = port["tracks"][owner]
        require(
            g.links(source, "evidence_for") == {owner}
            and terms.get("job", "").lower() == owner
            and track["table"] == terms["table"],
            "wrong grant owner",
        )
        if field:
            require(
                isinstance(stock, dict)
                and stock.get("uses_column") == limit["column"]
                and stock.get("basis") == owner + "_level",
                "grant axis",
            )
        else:
            shared = g.nodes[pool]["mechanics"]
            require(
                shared.get("column", shared.get("count_basis")) == limit["column"],
                "shared column",
            )
        first = int(track["rows"][0][limit["column"]])
    account = funding["accounts"].get(pool)
    require(
        account and type(account["capacity"]) is int and account["capacity"] == first,
        "capacity drift",
    )
    routes = [r for r in lanes.values() if r["pool"] == pool]
    require(
        len(routes) == 1 and routes[0]["sources"] == [source],
        "ambiguous quantity route",
    )
    effect = routes[0]["effect"]
    benefit = None
    benefits = terms.get("benefits", [])
    if "healing_addends" in benefits:
        require(
            basis == "limit"
            and rule["healing_addends"][1] == owner + "_level"
            and effect["kind"] == "heal"
            and type(effect.get("add")) is int
            and effect["add"] == 1,
            "healing axis",
        )
        benefit = "rank_add"
    elif "uses_and_temporary_hp_source" in benefits:
        require(
            basis == "bonus"
            and field == "uses_and_temporary_hp_source"
            and effect["kind"] == "bundle"
            and [v["amount"] for v in effect["effects"] if v["kind"] == "temporary"]
            == [first],
            "temporary axis",
        )
        benefit = "bonus_temporary"
    else:
        require(effect["kind"] not in {"heal", "bundle"}, "unlinked amount")
    return pool, dict(source=source, basis=basis, benefit=benefit)


def compile_funding(graph, programs, policy, menu):
    result = profile(graph, programs, policy, menu)
    program = result["program"]
    funding = program["ports"]["funding"]
    progression = compile_ranks(graph)
    port = progression["ports"]["progression"]
    bindings = {}
    for edge in graph.edges:
        if edge["predicate"] != REL:
            continue
        found = binding(graph, port, edge, funding)
        if found is not None:
            account, link = found
            require(account not in bindings, "duplicate variable account")
            bindings[account] = link
    require(bindings, "missing quantity links")
    quantities = dict(progression=digest(canonical(progression)), bindings=bindings)
    funding["quantities"] = quantities
    program["proof"] = digest(canonical([program["proof"], quantities]))
    result["digest"] = digest(canonical(program))
    return result
