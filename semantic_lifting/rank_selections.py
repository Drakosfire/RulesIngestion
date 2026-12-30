"""Lower witnessed ordinary choice domains. Never grants or inventory."""

from collections import defaultdict

from semantic_lifting.reviewed import require, canonical, digest


def normalized(label):
    return label.replace("’", "'")


def compile_choices(g, root, port, cite):
    policy = g.nodes[root]["rank_policy"].get("selection")
    limits = [e for e in g.edges if e["predicate"] == "selection_limits"]
    tables = {k for k, n in g.nodes.items() if "selection_witness" in n}
    if policy is None:
        require(not limits and not tables, "undeclared selections")
        return None
    require(
        set(policy) == {"scope", "higher", "count"} and type(policy["count"]) is int,
        "selection policy",
    )
    require(
        cite(policy["scope"])["mechanics"]["level_basis"] == "individual_class_level"
        and cite(policy["higher"])["mechanics"]["grants_prepared_spells"] is False,
        "selection basis",
    )
    pools = port["pools"]
    sources = set(pools["sources"]) | set(pools["independent"])
    require(
        len(limits) == len(sources) == policy["count"]
        and {e["subject"] for e in limits} == sources,
        "selection coverage",
    )
    profiles = {}
    legends = {}
    for e in limits:
        owner = e["subject"]
        require(
            set(e)
            == {
                "subject",
                "predicate",
                "object",
                "prepared",
                "cantrips",
                "legend",
                "rule_hash",
            },
            "limit fields",
        )
        rule = cite(e["object"])["mechanics"]
        require(digest(canonical(rule)) == e["rule_hash"], "changed selection policy")
        legends[owner] = e["legend"]
        track = port["tracks"][owner]
        refs = [
            rule[k]
            for k in (
                "table",
                "preparation_count_source",
                "slot_level_source",
                "slot_source",
            )
            if k in rule
        ]
        require(
            all(t == track["table"] for t in refs)
            and (refs or track["table"] in g.links(e["object"], "uses_concept")),
            "limit basis",
        )
        book = rule.get("requires_book_membership", False)
        require(type(book) is bool, "selection gate")
        if "maximum_level_column" in rule:
            require(
                pools["independent"][owner]["tier"] == rule["maximum_level_column"],
                "local tier",
            )
        prepared = e["prepared"]
        cantrips = e["cantrips"]
        require(
            prepared
            and prepared != cantrips
            and all(
                rule[k] == prepared
                for k in ("count_column", "preparation_count_column")
                if k in rule
            ),
            "limit binding",
        )
        for row in track["rows"]:
            require(
                all(
                    k in row
                    and isinstance(row[k], str)
                    and row[k].isdecimal()
                    and int(row[k]) > 0
                    for k in (prepared, cantrips)
                    if k is not None
                ),
                "selection counts",
            )
        profiles[owner] = dict(
            prepared=prepared,
            cantrips=cantrips,
            requires_collection=book,
            options={},
            holds={},
        )
    membership = defaultdict(set)
    owners = defaultdict(list)
    reverse = "listed_spell_identity_not_grant_or_preparation"
    forward = {
        "listed_in_not_prepared",
        "spell_list_membership_preparation_not_asserted",
        "cleric_list_membership_preparation_not_asserted",
    }
    for e in g.edges:
        a, b = e["subject"], e["object"]
        if e["predicate"] == "class_list_for":
            owners[a].append(b)
        if e["predicate"] == "uses_concept":
            if b in tables and e.get("role") in forward:
                membership[b].add(a)
            if a in tables and e.get("role") == reverse:
                membership[a].add(b)
    require(set(owners) == tables, "list scope")
    by_title = {}
    expected = set()
    for key, node in g.nodes.items():
        if node.get("definition_witness", {}).get("family") != "spell":
            continue
        spell = cite(key)
        title = normalized(spell["name"])
        require(
            title not in by_title
            and spell["classes"]
            and type(spell["level"]) is int
            and spell["level"] >= 0,
            "option identity",
        )
        by_title[title] = key
        for owner in spell["classes"]:
            require(owner in profiles and (owner, key) not in expected, "option owner")
            expected.add((owner, key))
    for table in sorted(tables):
        n = cite(table)
        witness = n["selection_witness"]
        cite(witness["legend"])
        tier = n["list_tier"]
        require(
            len(owners[table]) == 1
            and owners[table][0] in legends
            and witness["legend"] == legends[owners[table][0]]
            and witness["rows_hash"] == digest(canonical(n["rows"]))
            and n["rows"]
            and witness["size"] == len(n["rows"])
            and type(tier) is int,
            "list shape",
        )
        owner = owners[table][0]
        for row in n["rows"]:
            key = by_title.get(normalized(row[0]))
            require(
                (owner, key) in expected and key in membership[table], "list identity"
            )
            expected.remove((owner, key))
            membership[table].remove(key)
            node = g.nodes[key]
            require(
                node["level"] == tier and (tier or profiles[owner]["cantrips"]),
                "option tier",
            )
            if row[1] != node["school"]:
                profiles[owner]["holds"][key] = "conflicting_classification"
            else:
                profiles[owner]["options"][key] = tier
        require(not membership[table], "unprinted list link")
    for owner, key in sorted(expected):
        profiles[owner]["holds"][key] = "missing_row"
    require(all(v["options"] for v in profiles.values()), "empty provider")
    return dict(
        sources=profiles,
        labels={k: g.nodes[k]["name"] for k in sorted(by_title.values())},
    )
