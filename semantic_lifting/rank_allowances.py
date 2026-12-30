"""Source-owned maxima. No expenditure, recovery or grant follows from a limit."""

from .reviewed import canonical, digest, require


def bind(g, tracks, source, path, cite):
    rule = cite(source)
    links = [
        e
        for e in g.edges
        if e["predicate"] == "feature_evidence_for" and e["subject"] == source
    ]
    require(len(links) == 1, "allowance owner")
    owner_link = links[0]
    owner, first = owner_link["object"], owner_link["rank"]
    require(
        owner in tracks
        and type(first) is int
        and 1 <= first <= len(tracks[owner]["rows"])
        and type(rule.get("class_level", first)) is int
        and rule.get("class_level", first) == first
        and g.links(source, "evidence_for") == {owner},
        "allowance milestone",
    )
    track = tracks[owner]
    table = track["table"]
    require(g.links(owner, "uses_progression") == {table}, "allowance track")
    fields = rule["mechanics"]
    require(
        type(path) is list and path and all(type(x) is str and x for x in path),
        "allowance path",
    )
    for name in path[:-1]:
        fields = fields.get(name)
        require(type(fields) is dict, "allowance field")
    column = fields.get(path[-1])
    links = g.links(source, "uses_concept") & {t["table"] for t in tracks.values()}
    require(
        (links == {table} or (not links and fields.get("table") == table))
        and fields.get("table", table) == table
        and type(column) is str
        and column,
        "allowance table",
    )
    for rank, row in enumerate(track["rows"], 1):
        require(column in row, "missing allowance column")
        value = row[column]
        require(
            value is None
            if rank < first
            else (
                type(value) is str
                and value.isascii()
                and value.isdecimal()
                and not value.startswith("0")
                and int(value) <= 65535
            ),
            "allowance cell",
        )
    return dict(
        subject=source,
        predicate="allowance_limit",
        object=table,
        owner=owner,
        rank=first,
        column=column,
        anchor=owner_link["anchor"],
        witness=digest(
            canonical([rule, owner_link, cite(table)["progression_witness"]])
        ),
    )


def allowances(g, root, tracks, cite):
    edges = [e for e in g.edges if e["predicate"].startswith("allowance_")]
    policy = g.nodes[root]["rank_policy"]
    if "allowances" not in policy:
        require(not edges, "undeclared allowances")
        return None
    paths = policy["allowances"]
    require(
        type(paths) is dict and paths and policy.get("branches") is True,
        "allowance policy",
    )
    expected = [bind(g, tracks, k, v, cite) for k, v in sorted(paths.items())]
    require(
        len({(e["object"], e["column"]) for e in expected}) == len(expected)
        and sorted(map(canonical, edges)) == sorted(map(canonical, expected)),
        "allowance evidence drift",
    )
    return {
        e["subject"]: dict(owner=e["owner"], rank=e["rank"], column=e["column"])
        for e in expected
    }
