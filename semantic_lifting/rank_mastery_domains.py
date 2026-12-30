"""Ranked selections over item definitions. Preserve ownership and dynamic training gates."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_collections import occurrence, positive, proof
from .rank_equipment import compile_training
from .rank_skills import sole
from .reviewed import canonical, digest, require

RELATIONS = {"ranked_pick_basis", "ranked_pick_item", "ranked_pick_exchange"}


def limits(source, track, policy, m, items):
    event = policy.get("event")
    require(isinstance(event, str) and event.strip(), "exchange required")
    require(
        all(
            m.get(k, "finish_" + event) == "finish_" + event
            for k in ("replace_event", "change_event", "replacement_event")
        ),
        "different event",
    )
    trained = m.get("requires_proficiency", False)
    rows = track["rows"]
    require(
        type(trained) is bool
        and rows
        and {"event", "change_page"} <= policy.keys()
        and policy.keys()
        <= {"column", "count", "traits", "maximum", "change_page", "event"}
        and ("column" in policy) != ("count" in policy),
        "selection terms",
    )
    if "count" in policy:
        require(policy["count"] in m and "column" not in m, "fixed limit")
        capacity = [positive(m[policy["count"]])] * len(rows)
    else:
        column = policy["column"]
        require(
            m.get("column", column) == column
            and m.get("table", track["table"]) == track["table"],
            "progression terms",
        )
        original = [r.get(column) for r in rows]
        require(
            all(isinstance(n, str) and n.isdecimal() for n in original),
            "missing capacity",
        )
        capacity = [positive(int(n)) for n in original]
    require(
        m.get("maximum_changes", policy.get("maximum")) == policy.get("maximum"),
        "change limit",
    )
    changes = (
        [positive(policy["maximum"])] * len(rows)
        if "maximum" in policy
        else list(capacity)
    )
    categories = {item["category"] for item in items.values()}
    require(
        set(m.get("weapon_categories", categories)) == categories, "category coverage"
    )
    tags = policy.get("traits", [])
    require(
        isinstance(tags, list)
        and all(
            isinstance(t, str) and any(t in item["traits"] for item in items.values())
            for t in tags
        )
        and len(tags) == len(set(tags)),
        "unresolved property",
    )
    domain = {k for k, item in items.items() if set(tags) <= set(item["traits"])}
    require(
        all(s <= n <= len(domain) for s, n in zip(changes, capacity, strict=True)),
        source,
    )
    return domain, trained, capacity, changes


def bind(g, ranks, training, policies, tracks=None):
    owners = [
        (e["subject"], e["object"])
        for e in g.edges
        if e["predicate"] == "grants_selection"
    ]
    require(
        owners
        and len(owners) == len(set(k for _, k in owners))
        and set(policies) == {k for _, k in owners},
        "selection coverage",
    )
    items = {
        k: item for k, item in training["items"].items() if item["kind"] == "weapon"
    }
    options = {}
    for key, row in items.items():
        effect = g.concept(key, "listed_mastery_requires_unlock")
        label = g.nodes[key]["mastery"]
        require(
            effect == "mastery_" + label.lower() and g.links(effect, "supported_by"),
            "unverified item effect",
        )
        options[key] = dict(name=row["label"], effect=effect, property=label)
    edges = []
    groups = {}
    for owner, key in sorted(owners):
        if tracks is not None and owner not in tracks:
            continue
        policy = policies[key]
        track = ranks["tracks"][owner]
        basis = track["table"]
        require(g.links(key, "uses_progression") == {basis}, "progression owner")
        anchor = occurrence(g, ranks, owner, key, owner)
        domain, gate, counts, changes = limits(
            key, track, policy, g.nodes[key].get("mechanics", {}), items
        )
        initial = sole(
            [
                s
                for s in training["scopes"].values()
                if s["track"] == owner and s["phase"] == "initial"
            ],
            "initial training",
        )
        original = domain.intersection(initial["items"]) if gate else domain
        prior = [
            e["object"]
            for e in g.edges
            if e["subject"] == key and e["predicate"] == "may_master"
        ]
        require(sorted(prior) == sorted(original), "first rank eligibility")
        event = policy["event"]
        witnesses = sorted(
            k
            for k in g.links(key, "supported_by")
            if g.evidence[k]["pdf_page"] == policy["change_page"]
        )
        require(
            witnesses
            and g.nodes.get(event, {}).get("type") == "Concept"
            and g.links(event, "supported_by"),
            "exchange evidence",
        )
        edges.append(
            dict(subject=key, predicate="ranked_pick_basis", object=basis, terms=policy)
        )
        edges.append(
            dict(
                subject=key,
                predicate="ranked_pick_exchange",
                object=event,
                witnesses=witnesses,
            )
        )
        edges.extend(
            dict(
                subject=key,
                predicate="ranked_pick_item",
                object=i,
                requires_training=gate,
            )
            for i in sorted(domain)
        )
        groups[key] = dict(
            track=owner,
            anchor=anchor["anchor"],
            rank=anchor["rank"],
            limits=counts,
            requires_training=gate,
            items=sorted(domain),
            changes=changes,
            event="finish_" + event,
            source=event,
        )
    require(groups, "missing controls")
    return edges, dict(groups=groups, options=options)


def verify(g, ranks, training):
    actual = [e for e in g.edges if e["predicate"] in RELATIONS]
    policies = {
        e["subject"]: e["terms"]
        for e in actual
        if e["predicate"] == "ranked_pick_basis"
    }
    expected, port = bind(g, ranks, training, policies)
    require(
        sorted(map(canonical, expected)) == sorted(map(canonical, actual)),
        "ranked selection drift",
    )
    return expected, port


def compile_domains(g, units):
    ranks = compile_ranks(g)
    training = compile_training(g, units)
    expected, port = verify(
        g, ranks["ports"]["progression"], training["ports"]["equipment_training"]
    )
    refs = {e[k] for e in expected for k in ("subject", "object")}
    refs.update(r["effect"] for r in port["options"].values())
    refs.update(r["track"] for r in port["groups"].values())
    port.update(
        progression=digest(canonical(ranks)),
        equipment_training=digest(canonical(training)),
    )
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(g, refs), expected])),
        ports=dict(ranked_selection=port),
    )
