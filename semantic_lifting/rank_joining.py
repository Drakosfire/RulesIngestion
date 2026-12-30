"""Additional training comes from the entry rule. A return is not another entry."""

from .common_program import SCHEMA
from .rank_grant_choices import compile_grants
from .rank_skills import compile_skills, sole
from .reviewed import canonical, digest, require


def bind(g, core, grants, roles):
    basis = sole(
        [
            e["object"]
            for e in g.edges
            if e["predicate"] == "training_basis" and e.get("role") == "later"
        ],
        "entry basis",
    )
    sources = {}
    links = []
    offers = {}
    families = {
        e["object"]: e["values"] for e in g.edges if e["predicate"] == "grant_dimension"
    }

    def cite(node):
        refs = g.links(node, "supported_by")
        require(
            node in g.nodes and refs and refs <= g.evidence.keys(),
            "entry training evidence",
        )
        return [g.nodes[node], sorted(refs)]

    for owner, base in sorted(core["choices"].items()):
        source = sole(list(g.links(owner, "entry_source")), "entry source")
        require(source in roles and source not in sources.values(), "unreviewed entry")
        selection = roles[source]
        require(type(selection) is dict, "entry scope")
        sources[owner] = source
        evidence = [cite(basis), cite(source), cite(base["source"])]
        terms = []
        for slot, spec in sorted(selection.items()):
            require(
                type(slot) is str
                and slot.isidentifier()
                and type(spec) is dict
                and set(spec) == {"domain", "count", "label"}
                and type(spec["label"]) is str
                and spec["label"].strip(),
                "training terms",
            )
            domain = spec["domain"]
            if domain == "initial":
                target = base["source"]
                allowed = base["allowed"]
            else:
                require(type(domain) is str and domain in families, "training family")
                target = domain
                evidence.append(cite(target))
                allowed = sorted(families[target])
                require(
                    all(grants["tools"].get(k) == families[target][k] for k in allowed),
                    "tool names",
                )
            field = spec["count"]
            require(type(field) is str, "training count source")
            fixed = field == "fixed"
            if fixed:
                require(domain != "initial" and len(allowed) == 1, "fixed dimension")
                count = 1
            else:
                count = g.nodes[source].get("mechanics", {}).get(field)
            require(type(count) is int and 0 < count <= len(allowed), "training count")
            key = source + "/" + slot
            require(
                key not in offers and key not in grants["offers"], "award collision"
            )
            offers[key] = dict(
                owner=source,
                track=owner,
                kind="entry",
                label=spec["label"],
                allowed=allowed,
                awards=[dict(rank=1, count=count)],
                fixed=fixed,
            )
            terms.append(
                dict(
                    subject=source,
                    predicate="joining_domain",
                    object=target,
                    slot=slot,
                    **spec,
                )
            )
        proof = digest(canonical([owner, evidence, terms]))
        links.append(
            dict(
                subject=owner,
                predicate="joining_scope",
                object=source,
                slots=sorted(selection),
                witness=proof,
            )
        )
        links.extend(terms)
    require(set(sources.values()) == roles.keys(), "unused entry")
    return links, dict(sources=sources, offers=offers)


def verify(g, core, port):
    actual = [
        e for e in g.edges if e["predicate"] in {"joining_domain", "joining_scope"}
    ]
    roles = {e["object"]: {} for e in actual if e["predicate"] == "joining_scope"}
    for edge in actual:
        if edge["predicate"] != "joining_domain":
            continue
        require(
            edge["subject"] in roles
            and {"slot", "domain", "count", "label"} <= edge.keys(),
            "orphan dimension",
        )
        roles[edge["subject"]][edge["slot"]] = {
            k: edge[k] for k in ("domain", "count", "label")
        }
    expected, result = bind(g, core, port, roles)
    require(
        sorted(map(canonical, actual)) == sorted(map(canonical, expected)),
        "joining drift",
    )
    return expected, result


def compile_joining(g):
    skills = compile_skills(g)
    grants = compile_grants(g)
    expected, result = verify(g, skills["ports"]["skills"], grants["ports"]["grants"])
    result["grants"] = digest(canonical(grants))
    return dict(
        schema=SCHEMA,
        ports=dict(joining=result),
        held=[],
        proof=digest(canonical([result, expected])),
    )
