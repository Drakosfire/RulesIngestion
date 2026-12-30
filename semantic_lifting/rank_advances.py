"""Compile permanent increments independently of when or how an award was earned."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_feat_choices import compile_elections
from .rank_scores import compile_scores, integer
from .rank_skills import sole
from .reviewed import canonical, digest, require


def allocation(meta, axes, automatic):
    labels = {v: k for k, v in axes.items()}
    require(labels and len(labels) == len(axes), "axis labels")
    caps = [meta[k] for k in ("max", "cap", "max_score") if k in meta]
    cap = sole(caps, "one score bound")
    require(integer(cap), "invalid cap")
    if "increase_patterns" in meta:
        require(
            not automatic
            and not {"increase", "scores", "abilities", "allowed"}.intersection(meta),
            "conflicting shapes",
        )
        patterns = meta["increase_patterns"]
        allowed = sorted(axes)
    else:
        keys = [key for key in ("scores", "abilities", "allowed") if key in meta]
        refs = meta[sole(keys, "one restricted set")]
        require(
            type(refs) is list
            and refs
            and all(v in labels for v in refs)
            and len(set(refs)) == len(refs),
            "invalid dimensions",
        )
        allowed = sorted(labels[v] for v in refs)
        patterns = [[meta.get("increase")] * (len(allowed) if automatic else 1)]
    require(
        type(patterns) is list
        and patterns
        and all(
            type(p) is list
            and 0 < len(p) <= len(allowed)
            and all(integer(n) and n <= cap for n in p)
            for p in patterns
        ),
        "invalid increments",
    )
    patterns = sorted(sorted(p) for p in patterns)
    require(len(set(map(tuple, patterns))) == len(patterns), "duplicate shape")
    return dict(allowed=allowed, patterns=patterns, cap=cap)


def terms(g, policy, axes, branches, options):
    touched = {}

    def cite(key):
        refs = g.links(key, "supported_by")
        require(
            key in g.nodes and refs and refs <= g.evidence.keys(), "uncited increase"
        )
        touched[key] = sorted(refs)
        return g.nodes[key]

    cite(policy["root"])
    supplements = policy["supplement"]
    fixed = policy["automatic"]
    require(
        set(supplements) <= set(fixed)
        and not set(fixed).intersection(policy["elective"])
        and len(set(fixed)) == len(fixed),
        "award scope",
    )
    links = []
    definitions = {}
    selected = {}
    scheduled = {}
    for key, direction in sorted(policy["elective"].items()):
        node = cite(key)
        require(direction in ("self", "out", "in"), "grant orientation")
        if direction == "self":
            owners = {key} & options.keys()
        else:
            require(policy["root"] in g.links(key, "uses_concept"), "missing dimension")
            owners = {
                e["subject" if direction == "in" else "object"]
                for e in g.edges
                if e["predicate"] == "uses_concept"
                and not e.get("role")
                and e["object" if direction == "in" else "subject"] == key
            } & options.keys()
        require(
            owners and (direction == "in" or len(owners) == 1),
            "missing or ambiguous owner",
        )
        definitions[key] = allocation(node.get("mechanics", {}), axes, False)
        for owner in sorted(owners):
            cite(owner)
            require(owner not in selected, "ambiguous improvement")
            selected[owner] = key
            links.append(dict(subject=owner, predicate="grants_increment", object=key))
    unchanged = policy["unchanged"]
    require(
        len(unchanged) == len(set(unchanged))
        and set(unchanged) == options.keys() - selected.keys(),
        "unclassified elective",
    )
    for key in sorted(fixed):
        node = cite(key)
        matches = [
            (track, ref, feature)
            for track, b in branches.items()
            for ref, feature in b["definitions"].items()
            if key in feature["refs"]
        ]
        track, ref, feature = sole(matches, "one milestone")
        owner = feature["owner"]
        ranks = [r["rank"] for r in branches[track]["entries"] if ref in r["anchors"]]
        require(
            ranks == [feature["rank"]] == [node.get("class_level")]
            and g.links(key, "feature_evidence_for") == {owner},
            "schedule drift",
        )
        require(("mechanics" in node) != (key in supplements), "one allocation witness")
        definitions[key] = allocation(
            node.get("mechanics", supplements.get(key)), axes, True
        )
        at = dict(
            owner=owner, track=track, anchor=ref, rank=ranks[0], label=feature["title"]
        )
        scheduled[key] = at
        links.append(
            dict(subject=owner, predicate="grants_increment", object=key, at=at)
        )
    for key, rule in sorted(definitions.items()):
        links.append(
            dict(
                subject=key,
                predicate="increases_score",
                object=policy["root"],
                terms=rule,
            )
        )
    proof = digest(
        canonical(
            [policy, links, [(k, g.nodes[k], touched[k]) for k in sorted(touched)]]
        )
    )
    for edge in links:
        edge["witness"] = proof
    return (
        links,
        dict(rules=definitions, selected=selected, scheduled=scheduled),
        sorted(touched),
    )


def verify_edges(g, expected):
    actual = [
        e for e in g.edges if e["predicate"] in {"grants_increment", "increases_score"}
    ]
    require(
        sorted(map(canonical, actual)) == sorted(map(canonical, expected)),
        "increment drift",
    )


def compile_advances(g):
    root = sole(
        [k for k, v in g.nodes.items() if "increment_policy" in v], "increment policy"
    )
    policy = g.nodes[root]["increment_policy"]
    require(policy["root"] == root, "increment root")
    levels = compile_ranks(g)
    starting = compile_scores(g)
    awards = compile_elections(g)
    edges, port, _ = terms(
        g,
        policy,
        starting["ports"]["allocation"]["axes"],
        levels["ports"]["progression"]["branches"],
        awards["ports"]["elections"]["options"],
    )
    verify_edges(g, edges)
    port["allocation"] = digest(canonical(starting))
    port["elections"] = digest(canonical(awards))
    return dict(
        schema=SCHEMA,
        ports=dict(advances=port),
        held=[],
        proof=digest(canonical([port, edges])),
    )
