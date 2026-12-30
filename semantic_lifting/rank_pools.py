"""Compile witnessed contributions and capacity columns, never spell permissions."""

from semantic_lifting.reviewed import require


def compile_pools(g, root, tracks, cite, table):
    edges = [e for e in g.edges if e["predicate"].startswith("pool_")]
    policies = {k for k, n in g.nodes.items() if "pool_binding" in n}
    base = g.nodes[root]["rank_policy"]
    if not edges and not policies and "pools" not in base:
        return None
    require(base.get("pools") == "weighted", "pool declaration")

    def take(key, allowed):
        hits = [e for e in edges if e["subject"] == key and e["predicate"] in allowed]
        require(len(hits) == 1, "pool relation")
        e = hits[0]
        require(
            set(e) == {"subject", "predicate", "object", *allowed[e["predicate"]]},
            "pool fields",
        )
        edges.remove(e)
        return e

    policy = take(root, {"pool_policy": ()})["object"]
    require(policies == {policy}, "pool owner")
    node = cite(policy)
    spec = node["pool_binding"]
    data = node["mechanics"]
    target = take(policy, {"pool_schedule": ()})["object"]
    scope = take(policy, {"pool_scope": ()})["object"]
    rule = cite(scope)["mechanics"]
    require(
        {target, scope} <= g.links(policy, "uses_concept")
        and target == data["table"]
        and data["rounding"] == "up"
        and data["open_adjudication"]
        and rule["fallback"] == spec["fallback"]
        and type(rule[spec["min"]]) is int
        and rule[spec["min"]] == 2,
        "pool basis",
    )
    meta = cite(target)["progression_witness"]
    require(
        meta["axis"] == "combined"
        and meta["layout"] == "vector"
        and all(len(t["rows"]) == meta["count"] for t in tracks.values()),
        "schedule axis",
    )
    tiers = meta["columns"][1:]
    require(tiers and all(tiers), "pool tiers")
    schedule = []
    for row in table(g, target).values():
        counts = [row[t] for t in tiers]
        require(
            all(v is None or type(v) is int and v > 0 for v in counts) and any(counts),
            "pool counts",
        )
        schedule.append(counts)

    weights = spec["divisors"]
    require(
        weights
        and all(type(v) is int and v >= 1 for v in weights.values())
        and set(data) == set(weights) | {"table", "rounding", "open_adjudication"},
        "divisors",
    )
    domains = {}
    for name in weights:
        for label in data[name]:
            require(label not in domains, "overlapping contribution")
            domains[label] = name
    tagged = {}
    for e in g.edges:
        if (
            e["predicate"] == "feature_evidence_for"
            and e["object"] in tracks
            and g.nodes[e["subject"]].get("mechanics", {}).get("resource")
            == spec["separate_feature"]
        ):
            facts = g.nodes[e["subject"]]["mechanics"]
            if "common_level_column" in facts:
                require(e["object"] not in tagged, "duplicate independent pool")
                tagged[e["object"]] = e["subject"]
    sources = {}
    independent = {}
    for key, track in tracks.items():
        label = g.nodes[key]["definition_witness"]["title"]
        group = domains.pop(label, None)
        edge = take(
            key,
            {
                "pool_contributes": ("group", "fields"),
                "pool_independent": (),
                "pool_none": (),
            },
        )
        source = edge["object"]
        columns = g.nodes[track["table"]]["progression_witness"]["columns"]
        fields = [t for t in tiers if t in columns]
        if edge["predicate"] == "pool_none":
            require(
                source == track["table"] and not fields and group is None,
                "missing contribution",
            )
            continue
        feature = cite(source)
        local = take(source, {"pool_local_schedule": ("refs",)})
        require(
            local["object"] == track["table"]
            and local["refs"] == sorted(g.links(source, "supported_by"))
            and local["refs"]
            and feature.get("type") == "Rule"
            and type(feature.get("class_level")) is int,
            "unverified source schedule",
        )
        require(
            g.links(source, "feature_evidence_for") == {key}
            and feature["class_level"] == 1,
            "capacity owner",
        )
        facts = feature.get("mechanics", {})
        if edge["predicate"] == "pool_contributes":
            require(
                group
                and group == edge["group"]
                and fields
                and fields == edge["fields"] == tiers[: len(fields)]
                and facts.get("table", track["table"]) == track["table"],
                "wrong pool",
            )
            for row in track["rows"]:
                require(
                    any(row[t] for t in fields)
                    and all(row[t] is None or positive(row[t]) for t in fields),
                    "invalid local count",
                )
            sources[key] = dict(divisor=weights[group], fields=fields)
        else:
            require(
                tagged.pop(key, None) == source
                and not fields
                and not group
                and facts["resource"] == spec["separate_feature"]
                and facts["casts_at_slot_level"] is True,
                "wrong independent pool",
            )
            count, tier = facts["slot_count_column"], facts["common_level_column"]
            require(count != tier and {count, tier} <= set(columns), "tier columns")
            require(
                all(
                    positive(r[count])
                    and positive(r[tier])
                    and int(r[tier]) <= len(tiers)
                    for r in track["rows"]
                ),
                "invalid separate count",
            )
            independent[key] = dict(count=count, tier=tier)
    require(not domains and not edges and not tagged and sources, "pool closure")
    return dict(
        sources=sources,
        independent=independent,
        schedule=schedule,
        minimum=rule[spec["min"]],
        rounding="ceil_agreement",
    )


def positive(x):
    return isinstance(x, str) and x.isascii() and x.isdigit() and int(x) > 0
