"""Resolve configured elective categories, requirements and award origins from Gold."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_grant_choices import compile_grants
from .rank_scores import compile_scores
from .rank_skills import sole
from .reviewed import canonical, digest, require


def candidates(g, policy, axes, branches, cite):
    # The definition witness determines membership. A category annotation is
    # required even for a definition without any prerequisite.
    roots = {
        k
        for k, v in g.nodes.items()
        if v.get("definition_witness", {}).get("family") == "feat"
    }
    groups = policy["groups"]
    members = [k for keys in groups.values() for k in keys]
    require(
        roots
        and set(members) == roots
        and len(members) == len(roots)
        and policy["qualified"].keys() <= roots,
        "unclassified or duplicate elective",
    )
    result = {}
    for category, keys in sorted(groups.items()):
        require(type(category) is str and category.strip() and keys, "empty category")
        for key in sorted(keys):
            node = cite(key)
            label = node["definition_witness"]["title"]
            meta = node.get("mechanics", {})
            level = node.get("minimum_level", 0)
            repeat = meta.get("repeatable", False)
            require(
                type(level) is int and level >= 0 and type(repeat) is bool and label,
                "elective limits",
            )
            values = []
            if key in policy["qualified"]:
                rule, domain = policy["qualified"][key]
                require(
                    {rule, domain} <= g.links(key, "has_rule")
                    and cite(rule)["mechanics"].get("requires_different_list") is True,
                    "qualified repetition",
                )
                values = cite(domain)["available_lists"]
                require(
                    type(values) is list
                    and values
                    and len(set(values)) == len(values)
                    and all(type(v) is str and v.strip() for v in values),
                    "variant domain",
                )
                repeat = True
            ability = []
            threshold = meta.get("minimum_score")
            if "any_ability" in meta or "minimum_score" in meta:
                choices = meta.get("any_ability")
                require(
                    type(threshold) is int
                    and threshold > 0
                    and type(choices) is list
                    and choices
                    and len(choices) == len(set(choices)),
                    "score requirement",
                )
                ability = sorted(
                    sole([k for k, v in axes.items() if v == name], "score dimension")
                    for name in choices
                )
            needs = []
            if "requires_feature" in meta:
                for track, branch in sorted(branches.items()):
                    for ref, feature in sorted(branch["definitions"].items()):
                        if feature["title"] == meta["requires_feature"]:
                            needs.append([track, ref])
                require(needs, "unknown prerequisite feature")
            result[key] = dict(
                label=label,
                category=category,
                level=level,
                repeat=repeat,
                variants=values,
                any_axis=ability,
                minimum=threshold,
                features=needs,
            )
    return result


def terms(g, policy, axes, branches):
    require(
        set(policy)
        == {
            "root",
            "category_rule",
            "prerequisite_rule",
            "repeat_rule",
            "groups",
            "qualified",
            "fixed",
            "lineage",
            "milestones",
            "conditional",
        },
        "election policy",
    )
    touched = {}

    def cite(key):
        refs = g.links(key, "supported_by")
        require(
            key in g.nodes and refs and refs <= g.evidence.keys(), "elective evidence"
        )
        touched[key] = sorted(refs)
        return g.nodes[key]

    root = policy["root"]
    cite(root)
    require(
        cite(policy["category_rule"])["mechanics"].get(
            "category_specific_requires_match"
        )
        is True
        and cite(policy["repeat_rule"])["mechanics"].get("default_max_instances") == 1
        and cite(policy["prerequisite_rule"])["mechanics"].get("feature_can_waive")
        is True,
        "unsupported qualification principles",
    )
    options = candidates(g, policy, axes, branches, cite)
    fixed = policy["fixed"]
    require(
        cite(fixed["source"])["mechanics"] == {"count": 1, "source": "background"},
        "fixed origin",
    )
    awards = {}
    for key, node in sorted(g.nodes.items()):
        witness = node.get("definition_witness", {})
        if witness.get("family") != "background":
            continue
        cite(key)
        data = node.get("mechanics", {})
        attached = node.get("entitlement", {})
        if "feat" in data:
            require(not attached, "duplicate entitlement")
            selected = sole(
                [
                    k
                    for k in g.links(key, "uses_concept")
                    if k in options and options[k]["label"] == data["feat"]
                ],
                "fixed elective",
            )
            variant = data.get("feat_list")
        else:
            selected = attached.get("feature")
            variant = attached.get("list")
        require(
            selected in options and options[selected]["category"] == fixed["category"],
            "fixed category",
        )
        allowed = options[selected]["variants"]
        if variant is not None:
            variant = sole(
                [v for v in allowed if v.casefold() == variant.casefold()],
                "fixed variant",
            )
        require(bool(variant) == bool(allowed), "missing variant")
        awards[key] = dict(
            kind="fixed",
            owner=key,
            label=witness["title"],
            choice=selected,
            variant=variant,
        )
    for key, category in sorted(policy["lineage"].items()):
        cite(key)
        owner = sole(
            [
                k
                for k in g.links(key, "uses_concept")
                if g.nodes[k].get("definition_witness", {}).get("family") == "species"
            ],
            "lineage",
        )
        require(category in policy["groups"], "lineage category")
        awards[key] = dict(
            kind="origin",
            owner=owner,
            label=cite(owner)["definition_witness"]["title"],
            category=category,
        )
    used = set()
    alternatives = set()
    for track, branch in sorted(branches.items()):
        for ref, feature in sorted(branch["definitions"].items()):
            title = feature["title"]
            if title not in policy["milestones"]:
                continue
            used.add(title)
            rule = policy["milestones"][title]
            require(
                rule.keys() <= {"category", "alternatives"}
                and (rule["category"] is None or rule["category"] in policy["groups"]),
                "class domain",
            )
            alternate = rule.get("alternatives", {}).get(track)
            if alternate:
                require(alternate in feature["refs"], "alternative source")
                cite(alternate)
                alternatives.add((title, track))
            key = sole([k for k in feature["refs"] if k != alternate], "award witness")
            node = cite(key)
            owner = feature["owner"]
            ranks = [row["rank"] for row in branch["entries"] if ref in row["anchors"]]
            require(
                key not in awards
                and ranks
                and ranks == sorted(set(ranks))
                and (owner == track or owner in branch["branches"])
                and ranks[0] == feature["rank"] == node.get("class_level")
                and g.links(key, "feature_evidence_for") == {owner},
                "milestone source",
            )
            awards[key] = dict(
                kind="rank",
                owner=owner,
                track=track,
                anchor=ref,
                label=title,
                ranks=ranks,
                category=rule["category"],
                alternative=alternate,
            )
    require(
        used == policy["milestones"].keys()
        and alternatives
        == {
            (t, k)
            for t, r in policy["milestones"].items()
            for k in r.get("alternatives", {})
        },
        "unmatched award",
    )
    held = policy["conditional"]
    for key, reason in held.items():
        cite(key)
        require(
            key not in awards and type(reason) is str and reason.strip(),
            "conditional source",
        )
    edges = []
    for predicate, items in [
        ("elective_requirement", options),
        ("elective_source", awards),
        ("elective_pending", held),
    ]:
        for key, value in sorted(items.items()):
            edges.append(
                dict(subject=root, predicate=predicate, object=key, terms=value)
            )
    proof = digest(
        canonical(
            [policy, edges, [(k, g.nodes[k], touched[k]) for k in sorted(touched)]]
        )
    )
    for edge in edges:
        edge["witness"] = proof
    return edges, dict(options=options, awards=awards, pending=held), sorted(touched)


def verify_edges(g, edges):
    actual = [
        e
        for e in g.edges
        if e["predicate"]
        in {"elective_requirement", "elective_source", "elective_pending"}
    ]
    require(
        sorted(map(canonical, edges)) == sorted(map(canonical, actual)),
        "elective drift",
    )


def compile_elections(g):
    root = sole(
        [k for k, v in g.nodes.items() if "elective_policy" in v], "elective policy"
    )
    policy = g.nodes[root]["elective_policy"]
    require(root == policy["root"], "elective root")
    ranks = compile_ranks(g)
    axes = compile_scores(g)["ports"]["allocation"]["axes"]
    grants = compile_grants(g)
    edges, port, _ = terms(g, policy, axes, ranks["ports"]["progression"]["branches"])
    verify_edges(g, edges)
    port["progression"] = digest(canonical(ranks))
    port["grants"] = digest(canonical(grants))
    return dict(
        schema=SCHEMA,
        ports=dict(elections=port),
        held=sorted(port["pending"]),
        proof=digest(canonical([edges, port])),
    )
