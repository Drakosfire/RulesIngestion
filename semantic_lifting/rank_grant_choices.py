"""Resolve independent grant domains against sealed skills and award occurrences."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_skills import compile_skills, sole
from .reviewed import canonical, digest, require


def field(meta, key):
    require(
        type(key) is list and len(key) == 1 and type(key[0]) is str and key[0] in meta,
        "grant field",
    )
    return meta[key[0]]


def occurrence(branches, key, node, spec):
    track, anchor, feature = sole(
        [
            (name, ref, row)
            for name, branch in branches.items()
            for ref, row in branch["definitions"].items()
            if key in row["refs"]
        ],
        "grant owner",
    )
    branch = branches[track]
    owner = feature["owner"]
    levels = [row["rank"] for row in branch["entries"] if anchor in row["anchors"]]
    require(
        levels
        and node.get("class_level") == feature["rank"] == levels[0]
        and (owner == track or owner in branch["branches"])
        and levels == sorted(set(levels)),
        "grant rank",
    )
    meta = node.get("mechanics", {})
    if "by_rank" in spec:
        amounts = field(meta, spec["by_rank"])
        require(
            type(amounts) is dict and set(amounts) == set(map(str, levels)),
            "award amounts",
        )
        counts = [amounts[str(i)] for i in levels]
    else:
        ranks = field(meta, spec["ranks"]) if "ranks" in spec else [feature["rank"]]
        require(canonical(ranks) == canonical(levels), "award schedule")
        count = spec["count"]
        counts = [count if type(count) is int else field(meta, count)] * len(levels)
    return dict(track=track, owner=owner, label=feature["title"], anchor=anchor), list(
        zip(levels, counts)
    )


def grants(g, policy, core, branches):
    require(
        set(policy) == {"root", "factor", "variants", "grants"}
        and type(policy["factor"]) is int
        and policy["factor"] > 1
        and policy["grants"],
        "grant policy",
    )
    root = policy["root"]
    edges = []
    citations = {}

    def cite(key):
        refs = g.links(key, "supported_by")
        require(key in g.nodes and refs and refs <= g.evidence.keys(), "grant citation")
        citations[key] = sorted(refs)
        return g.nodes[key]

    cite(root)
    tools = {}
    variants = policy["variants"]
    seen = set()
    for key, node in sorted(g.nodes.items()):
        if node.get("definition_witness", {}).get("family") != "tool":
            continue
        cite(key)
        require(isinstance(node.get("name"), str) and node["name"].strip(), "tool name")
        if "variants" in node:
            seen.add(key)
            names = variants.get(key)
            require(
                type(names) is list
                and names
                and all(type(x) is str and x.strip() for x in names),
                "tool variants",
            )
            values = {key + "/" + s.lower(): s for s in names}
            require(len(values) == len(names), "duplicate variant")
        else:
            values = {key: node["name"]}
        require(not tools.keys() & values.keys(), "tool identity")
        tools.update(values)
        edges.append(
            dict(subject=root, predicate="grant_dimension", object=key, values=values)
        )
    require(
        seen == variants.keys() and tools and not tools.keys() & core["skills"].keys(),
        "tool domains",
    )
    skills = core["skills"]
    names = {s["label"]: k for k, s in skills.items()}
    offers = {}
    for key, spec in sorted(policy["grants"].items()):
        node = cite(key)
        meta = node.get("mechanics", {})
        kind = spec.get("type")
        expected = (
            {"type", "domain"}
            | ({"by_rank"} if "by_rank" in spec else {"count"})
            | ({"ranks"} if "ranks" in spec else set())
        )
        require(
            set(spec) == expected
            and kind in ("lineage", "elective", "award", "upgrade"),
            "grant terms",
        )
        if kind in ("lineage", "elective"):
            require(set(spec) == {"type", "domain", "count"}, "starting offer")
            schedule = [(0, field(meta, spec["count"]))]
            if kind == "lineage":
                owner = sole(
                    [
                        k
                        for k in g.links(key, "uses_concept")
                        if g.nodes.get(k, {})
                        .get("definition_witness", {})
                        .get("family")
                        == "species"
                    ],
                    "lineage",
                )
                identity = dict(
                    owner=owner, label=cite(owner)["definition_witness"]["title"]
                )
            else:
                witness = node.get("definition_witness", {})
                require(
                    witness.get("family") == "feat"
                    and type(meta.get("repeatable")) is bool,
                    "elective",
                )
                identity = dict(
                    owner=key, label=witness["title"], repeatable=meta["repeatable"]
                )
        else:
            identity, schedule = occurrence(branches, key, node, spec)
        domain = spec["domain"]
        if domain == "any":
            allowed = sorted(skills)
        elif domain == "mixed":
            require(
                kind == "elective" and meta.get("types") == ["skill", "tool"],
                "mixed grant",
            )
            allowed = sorted([*skills, *tools])
        elif domain == "initial":
            require(
                kind == "award" and identity["track"] in core["choices"],
                "unknown class",
            )
            allowed = core["choices"][identity["track"]]["allowed"]
        else:
            subset = field(meta, domain)
            require(
                type(subset) is list
                and all(type(x) is str and x in names for x in subset)
                and len(subset) == len(set(subset)),
                "skill domain",
            )
            allowed = sorted(names[x] for x in subset)
        require(
            all(type(n) is int and 0 < n <= len(allowed) for _, n in schedule),
            "award count",
        )
        row = dict(
            **identity,
            kind=kind,
            allowed=allowed,
            awards=[dict(rank=i, count=n) for i, n in schedule],
        )
        offers[key] = row
        edges.append(dict(subject=root, predicate="grant_selection", object=key, **row))
    proof = digest(
        canonical(
            [policy, edges, [(k, g.nodes[k], citations[k]) for k in sorted(citations)]]
        )
    )
    for edge in edges:
        edge["witness"] = proof
    return edges, dict(factor=policy["factor"], tools=tools, offers=offers)


def verify_edges(g, edges):
    actual = [
        e for e in g.edges if e["predicate"] in {"grant_selection", "grant_dimension"}
    ]
    require(
        sorted(map(canonical, edges)) == sorted(map(canonical, actual)), "grant drift"
    )


def compile_grants(g):
    root = sole([k for k, n in g.nodes.items() if "grant_policy" in n], "grant origin")
    policy = g.nodes[root]["grant_policy"]
    require(policy.get("root") == root, "grant root")
    ranks = compile_ranks(g)
    previous = compile_skills(g)
    core = previous["ports"]["skills"]
    require(core["progression"] == digest(canonical(ranks)), "incoherent rank")
    edges, port = grants(g, policy, core, ranks["ports"]["progression"]["branches"])
    verify_edges(g, edges)
    port["skills"] = digest(canonical(previous))
    return dict(
        schema=SCHEMA,
        ports=dict(grants=port),
        held=[],
        proof=digest(canonical([port, edges])),
    )
