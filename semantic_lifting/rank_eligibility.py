"""Project closed activation windows from reviewed incoming relationships."""

from .reviewed import canonical, digest, require


def milestone(g, key):
    refs = g.links(key, "supported_by")
    edges = [
        e
        for e in g.edges
        if e["predicate"] == "feature_evidence_for" and e["subject"] == key
    ]
    require(len(edges) == 1 and refs and refs <= g.evidence.keys(), "missing milestone")
    edge = edges[0]
    require(
        type(edge["rank"]) is int
        and edge["rank"] > 0
        and g.nodes[key]["class_level"] == edge["rank"]
        and g.links(key, "evidence_for") == {edge["object"]},
        "milestone mismatch",
    )
    return edge


def relationship(g, link, relation, pool):
    who, source = link["subject"], link["object"]
    rule = g.nodes[who]["mechanics"]
    terms = g.nodes[source]["mechanics"]
    entry = milestone(g, who)
    require(
        link.get("role")
        and rule.get("trigger")
        and entry["object"] == milestone(g, source)["object"],
        "consumer owner",
    )
    if relation == "activation":
        require(
            rule.get("action")
            and rule["action"] == terms["action"]
            and not rule.get("resource"),
            "activation timing",
        )
    else:
        require(
            relation == "alternative"
            and rule.get("resource") == pool
            and pool in g.links(who, "uses_concept")
            and "action" not in rule,
            "unrelated cost",
        )
    return dict(
        subject=who,
        object=source,
        predicate="activation_dependency",
        relation=relation,
        witness=digest(canonical([link, entry, rule, terms, relation])),
    )


def windows(g, program, release):
    port = program["ports"]["progression"]
    fund = release["program"]["ports"]["funding"]
    require(
        fund["quantities"]["progression"] == digest(canonical(program)),
        "unpaired ranks",
    )
    result = {}
    holds = {}
    expected = []
    for pool, link in fund["quantities"]["bindings"].items():
        source = link["source"]
        agent = release["predicates"][source]
        routes = [v for v in fund["choices"].values() if source in v["sources"]]
        if len(routes) != 1:
            holds[source] = "multiple routes"
            continue
        route = routes[0]
        if route["effect"]["kind"] not in {"bundle", "heal"} or not link["benefit"]:
            holds[source] = "incomplete outcome"
            continue
        require(
            route["sources"] == [source]
            and route["pool"] == pool
            and agent["accounts"] == [pool]
            and route["action"] == source
            and agent["level"] == 1
            and source not in result,
            "authority mismatch",
        )
        owners = g.links(source, "evidence_for")
        require(
            len(owners) == 1 and owners <= g.links(source, "uses_concept"), "ownership"
        )
        owner = next(iter(owners))
        incoming = [
            e
            for e in g.edges
            if e["predicate"] == "uses_concept" and e["object"] == source
        ]
        if "origin" in agent:
            evidence = g.nodes[owner]["definition_witness"]
            require(
                not incoming
                and "job" not in agent
                and evidence["family"] == "species"
                and evidence["title"] == agent["origin"]
                and link["basis"] == "bonus",
                "unsupported origin",
            )
            result[source] = dict(pool=pool, origin=evidence["title"])
            continue
        limit = port["allowances"][pool]
        level = milestone(g, source)["rank"]
        require(
            owner == limit["owner"] == agent["job"].lower()
            and level == limit["rank"] == 1,
            "source level",
        )
        table = port["tracks"][owner]["table"]
        entries = [e for e in incoming if e["subject"] == table]
        require(len(entries) == 1, "award link")
        stops = []
        for e in incoming:
            if e["subject"] == table:
                continue
            related = [
                v
                for v in g.edges
                if v["predicate"] == "activation_dependency"
                and v["subject"] == e["subject"]
                and v["object"] == source
            ]
            require(len(related) == 1, "unreviewed consumer")
            ref = relationship(g, e, related[0]["relation"], pool)
            expected.append(ref)
            if ref["relation"] == "activation":
                stops.append(milestone(g, e["subject"])["rank"])
        end = min(stops, default=len(port["levels"]) + 1)
        require(level < end <= len(port["levels"]) + 1, "source interval")
        result[source] = dict(pool=pool, track=owner, start=level, before=end)
    actual = [e for e in g.edges if e["predicate"] == "activation_dependency"]
    require(
        sorted(map(canonical, actual)) == sorted(map(canonical, expected)),
        "dependency drift",
    )
    for k in release["predicates"].keys() - result.keys() - holds.keys():
        holds[k] = "no linked quantity"
    return result, holds
