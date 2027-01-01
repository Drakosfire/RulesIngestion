"""Compile item-owned adjustments into the existing item port.

The source grammar lives in reviewed Gold relationships. Runtime consumers
receive typed property keys and observations, never passage text.
"""

from .reviewed import canonical, digest, require


def signature(graph, key, links, units):
    """Seal all reviewed terms and requirements as a single claim."""
    refs = graph.links(key, "supported_by")
    requirements = [
        e
        for e in graph.edges
        if e["subject"] == key
        and e["predicate"] in ("item_requirement_evidence", "recipient_requirement")
    ]
    return digest(
        canonical(
            dict(
                owner=key,
                witness=graph.nodes[key]["definition_witness"],
                locators={r: graph.evidence[r] for r in refs},
                terms=sorted(links, key=canonical),
                requirements=sorted(requirements, key=canonical),
                evidence={r: digest(units[r].encode()) for r in refs},
            )
        )
    )


def contribution(graph, key, links, units, resolve):
    root = graph.nodes[key]
    require(
        root["contribution_review"] == signature(graph, key, links, units),
        "incomplete contribution",
    )
    (header,) = [
        e
        for e in graph.edges
        if e["subject"] == key and e["predicate"] == "item_requirement_evidence"
    ]
    require(
        header["state"] == "required" and header["basis"] == "direct",
        "unresolved prerequisite",
    )
    bond = resolve("bond")
    require(
        header["object"] == bond["id"]
        and bond["mechanics"]["unattuned_default"] == "nonmagical"
        and graph.links(key, "recipient_requirement") == {bond["id"]},
        "unverified bond",
    )
    refs = graph.links(key, "supported_by")
    (body,) = refs - {header["evidence"]}
    require(
        header["evidence"] in refs
        and units[body]
        and graph.evidence[body]["pdf_page"] == root["definition_witness"]["page"],
        "body provenance",
    )
    terms = {}
    facts = {}
    for edge in links:
        role = edge["item_role"]
        if role == "bond":
            continue
        field, name = role.split(":", 1)
        target = resolve(role)["id"]
        require(
            edge["evidence"] == body
            and name
            and set(edge)
            == {"subject", "object", "predicate", "item_role", "evidence", "value"},
            "unreviewed fields",
        )
        value = edge["value"]
        if field == "add":
            require(
                target == name
                and type(value) is int
                and value != 0
                and abs(value) < 65536,
                "property",
            )
            terms[name] = value
        else:
            require(field == "when" and type(value) is bool, "condition")
            facts[name] = value
    require(terms and facts, "incomplete grant")
    return dict(requirements=facts, attuned=True, add=terms)
