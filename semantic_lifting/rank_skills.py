"""Compile independently owned fixed and selectable training. Never infer selections."""

from .common_program import SCHEMA
from .rank_scores import compile_scores
from .reviewed import canonical, digest, require
from .srd_program import one


def sole(rows, why):
    require(len(rows) == 1, why)
    return rows[0]


def facts(g, policy, tracks, allocation):
    require(
        set(policy)
        == {"root", "typical", "unique", "trained", "grant", "heading", "anchors"}
        and all(type(x) is str and x for role, x in policy.items() if role != "anchors")
        and type(policy["anchors"]) is dict,
        "training policy",
    )
    refs = {}
    edges = []

    def cite(k):
        sources = g.links(k, "supported_by")
        require(
            k in g.nodes
            and sources
            and sorted(sources - g.evidence.keys()) == policy["anchors"].get(k, []),
            "missing training evidence",
        )
        refs[k] = sorted(sources)
        return g.nodes[k]

    root = policy["root"]

    def add(key, kind, **row):
        edges.append(
            dict(subject=root, object=key, predicate="skill_source", role=kind, **row)
        )

    for role, k in sorted(policy.items()):
        if role not in {"heading", "anchors"}:
            cite(k)
            add(k, role)
    unique = policy["unique"]
    limit = g.nodes[unique]["mechanics"]["max_additions"]
    bonus = one(g.links(root, "uses_concept", "context"), "bonus")
    require(
        type(limit) is int
        and limit == 1
        and g.nodes[root]["mechanics"] == dict(add_proficiency_if_proficient=True)
        and g.nodes[root]["mechanics"]["add_proficiency_if_proficient"] is True
        and g.nodes[policy["trained"]]["mechanics"][
            "requires_proficiency_in_skill_used"
        ]
        is True
        and bonus in g.links(unique, "uses_concept", "context")
        and bonus in g.links(policy["trained"], "uses_concept", "context"),
        "training rule",
    )
    cite(one(g.links(bonus, "has_rule"), "bonus basis"))
    skills = {}
    labels = {}
    for key in sorted(g.links(policy["typical"], "uses_concept", "lists_skill")):
        label = cite(key)["label"]
        axis = one(g.links(key, "uses_concept", "typical_ability"), "typical ability")
        require(
            axis in allocation["axes"]
            and type(label) is str
            and label.strip()
            and label not in labels,
            "training dimension",
        )
        labels[label] = key
        skills[key] = dict(label=label, axis=axis)
        add(key, "dimension", **skills[key])
    require(skills and tracks and allocation["domains"], "empty skill population")

    def resolve(values):
        require(
            type(values) is list
            and values
            and all(type(x) is str and x in labels for x in values)
            and len(set(values)) == len(values),
            "skill references",
        )
        return sorted(labels[x] for x in values)

    fixed = {}
    for k in sorted(allocation["domains"]):
        n = cite(k)
        row = sole(
            [v["skills"] for v in (n, n.get("mechanics", {})) if "skills" in v],
            "fixed training",
        )
        fixed[k] = resolve(row)
        add(k, "fixed", grants=fixed[k])
    choices = {}
    seen = set()
    offers = [e for e in g.edges if e["predicate"] == "skill_offer"]
    require(len(offers) == len(tracks), "offer population")
    for k in sorted(tracks):
        cite(k)
        source = one(g.links(k, "entry_traits"), "initial source")
        table = cite(source)
        row = sole(
            [v for v in table["rows"] if v and v[0] == policy["heading"]],
            "choice source",
        )
        term = sole(
            [e for e in offers if e["subject"] == source and e["object"] == k],
            "training offer",
        )
        require(
            len(row) == 2
            and source not in seen
            and set(term)
            == {"subject", "predicate", "object", "count", "allowed", "row"}
            and term["row"] == digest(canonical(row)),
            "choice evidence",
        )
        seen.add(source)
        count = term["count"]
        allowed = resolve(term["allowed"])
        require(type(count) is int and 1 <= count <= len(allowed), "training count")
        choices[k] = dict(source=source, count=count, allowed=allowed)
        add(source, "choice", owner=k, count=count, allowed=allowed)
    witness = digest(
        canonical([policy, edges, [(k, g.nodes[k], refs[k]) for k in sorted(refs)]])
    )
    for edge in edges:
        edge["witness"] = witness
    return edges, dict(skills=skills, limit=limit, choices=choices, fixed=fixed)


def compile_skills(g):
    root = sole([k for k, v in g.nodes.items() if "skill_policy" in v], "skill policy")
    policy = g.nodes[root]["skill_policy"]
    require(policy["root"] == root, "skill origin")
    scores = compile_scores(g)
    alloc = scores["ports"]["allocation"]
    tracks = {e["object"] for e in g.edges if e["predicate"] == "rank_track"}
    edges, port = facts(g, policy, tracks, alloc)
    actual = [e for e in g.edges if e["predicate"] == "skill_source"]
    require(
        sorted(map(canonical, edges)) == sorted(map(canonical, actual)),
        "skill sources changed",
    )
    port["allocation"] = digest(canonical(scores))
    port["progression"] = alloc["progression"]
    return dict(
        schema=SCHEMA,
        ports=dict(skills=port),
        held=[],
        proof=digest(canonical([port, edges])),
    )
