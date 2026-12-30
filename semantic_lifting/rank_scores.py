"""Compile witnessed assignments independently of the rank and action programs."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .reviewed import canonical, digest, require
from .srd_program import one


def integer(n):
    return type(n) is int and n > 0


def facts(graph, policy):
    require(
        set(policy)
        == {"assignment", "dimensions", "generate", "adjust", "lookup", "family"}
        and all(type(s) is str and s for s in policy.values()),
        "allocation roles",
    )
    sources = {}

    def source(k):
        refs = graph.links(k, "supported_by")
        require(
            k in graph.nodes and refs and refs <= graph.evidence.keys(),
            "allocation citation",
        )
        sources[k] = sorted(refs)
        return graph.nodes[k]

    root = policy["assignment"]
    require(
        policy["adjust"] in graph.links(root, "uses_concept", "context"),
        "unconnected adjustment",
    )
    roles = {key: source(v) for key, v in policy.items() if key != "family"}
    axes = {
        k: source(k)["ability_label"]
        for k in sorted(graph.links(policy["dimensions"], "uses_concept", "ability"))
    }
    labels = {label: key for key, label in axes.items()}
    require(len(labels) == len(axes) > 0 and all(labels), "duplicate labels")
    rank = one((k for k, n in graph.nodes.items() if "rank_policy" in n), "progression")
    table = one(
        graph.links(
            policy["lookup"], "uses_concept", "canonical_score_modifier_lookup"
        ),
        "adjusted lookup",
    )
    require(
        graph.links(rank, "growth_basis", "modifier") == {table}
        and graph.links(rank, "training_axis") == set(axes),
        "incoherent progression",
    )
    source(table)
    edges = []

    def edge(role, key, **attrs):
        edges.append(
            dict(
                subject=root,
                predicate="allocation_source",
                role=role,
                object=key,
                **attrs,
            )
        )

    for key in roles:
        edge(key, policy[key])
    edge("result", table)
    fields = {}
    for k in sorted(graph.links(policy["generate"], "uses_concept", "context")):
        owner = source(k)
        terms = owner.get("mechanics", {})
        require(
            sum(
                [
                    owner.get("op") == "permutation",
                    "budget" in owner,
                    "dice_per_score" in terms,
                ]
            )
            == 1,
            "method semantics",
        )
        if owner.get("op") == "permutation":
            role = "array"
            values = owner["values"]
            require(
                len(values) == len(axes) and all(map(integer, values)), "permutation"
            )
            data = dict(values=values)
        elif "budget" in owner:
            role = "budget"
            key = one(graph.links(k, "uses_concept", "context"), "price table")
            require(
                terms["table"] == key
                and integer(terms["score_count"])
                and terms["score_count"] == len(axes)
                and terms["unspent_points"] == "source_does_not_require_exhaustion"
                and integer(owner["budget"]),
                "price terms",
            )
            costs = source(key)["costs"]
            require(
                costs
                and all(
                    i.isascii()
                    and i.isdigit()
                    and str(int(i)) == i
                    and integer(int(i))
                    and type(c) is int
                    and c >= 0
                    for i, c in costs.items()
                ),
                "prices",
            )
            edge("prices", key)
            data = dict(budget=owner["budget"], costs=costs)
        else:
            role = "roll"
            data = dict(
                count=terms["dice_per_score"],
                sides=terms["die_sides"],
                keep=terms["keep_highest"],
            )
            require(
                integer(terms["score_count"])
                and terms["score_count"] == len(axes)
                and all(map(integer, data.values()))
                and data["keep"] <= data["count"],
                "observed dice",
            )
        require(role not in fields, "ambiguous method")
        fields[role] = data
        edge(role, k)
    require(fields.keys() == {"array", "budget", "roll"}, "method coverage")
    boost = roles["adjust"]["mechanics"]
    patterns = boost["patterns"]
    cap = boost["score_cap"]
    require(
        boost["eligibility_basis"] == "selected_background"
        and integer(cap)
        and patterns
        and all(
            v and all(type(n) is int and n >= 0 for n in v) and sum(v) > 0
            for v in patterns
        ),
        "allocation patterns",
    )
    shapes = sorted({tuple(sorted(v)) for v in patterns})
    require(len(shapes) == len(patterns), "duplicate pattern")
    origins = {}
    seen = set()
    for k, n in sorted(graph.nodes.items()):
        page = n.get("definition_witness", {})
        if page.get("family") != policy["family"]:
            continue
        src = source(k)
        title = page["title"]
        domains = [
            v["ability_scores"]
            for v in [src, src.get("mechanics", {})]
            if "ability_scores" in v
        ]
        require(len(domains) == 1, "allocation domain")
        eligible = domains[0]
        require(
            title
            and title.casefold() not in seen
            and len(set(eligible)) == len(eligible)
            and set(eligible) <= labels.keys()
            and all(len(row) == len(eligible) for row in shapes),
            "incomplete domain",
        )
        seen.add(title.casefold())
        origins[k] = dict(label=title, allowed=sorted(labels[v] for v in eligible))
        edge("domain", k, **origins[k])
    require(origins, "empty domains")
    witness = digest(
        canonical(
            [
                policy,
                [
                    (key, graph.nodes[key], refs)
                    for key, refs in sorted(sources.items())
                ],
            ]
        )
    )
    for e in edges:
        e["witness"] = witness
    return edges, dict(
        axes=axes,
        methods=fields,
        patterns=[list(v) for v in shapes],
        cap=cap,
        domains=origins,
    )


def compile_scores(graph):
    k = one(
        (key for key, node in graph.nodes.items() if "allocation_policy" in node),
        "allocation root",
    )
    policy = graph.nodes[k]["allocation_policy"]
    require(policy["assignment"] == k, "misplaced policy")
    edges, port = facts(graph, policy)
    actual = [e for e in graph.edges if e["predicate"] == "allocation_source"]
    require(
        sorted(map(canonical, edges)) == sorted(map(canonical, actual)),
        "assignment evidence drift",
    )
    program = compile_ranks(graph)
    port["progression"] = digest(canonical(program))
    return dict(
        schema=SCHEMA,
        ports=dict(allocation=port),
        held=[],
        proof=digest(canonical([port, edges])),
    )
