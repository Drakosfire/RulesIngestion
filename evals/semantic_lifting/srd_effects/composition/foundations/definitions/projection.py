"""Source boundaries are evidence. They do not confer eligibility or payment."""

from semantic_lifting.reviewed import require


def resolve(hits, review):
    choices = review["anchors"]
    roots = {}
    used = set()
    for (family, h), candidates in hits.items():
        if len(candidates) == 1:
            key = candidates[0]
        else:
            require(family == "magic item" and h.label in choices, "unresolved heading")
            key = choices[h.label]
            require(not candidates or key in candidates, "outside candidate set")
            used.add(h.label)
        require(key not in roots, "anchor reused")
        roots[key] = (family, h)
    require(used == set(choices), "stale review")
    return roots


def ownership(rows, roots, review):
    evidence = {r["id"]: r for r in rows if r["kind"].endswith(" evidence")}
    actions = {r["id"] for r in rows if r["kind"] == "action"}
    approved = {}
    for owner, members in review["parents"].items():
        require(owner in roots or owner in actions, "unknown root")
        for k in members:
            require(
                k in evidence and k not in approved and k not in roots,
                "duplicate or stale parent",
            )
            approved[k] = owner
    single = set(review["standalone"])
    require(
        single <= evidence.keys()
        and not single.intersection(approved)
        and not single.intersection(roots),
        "standalone",
    )
    result = {}
    for k, r in evidence.items():
        if k in roots or k in single:
            result[k] = (k, "root")
        elif k in approved:
            result[k] = (approved[k], "review")
        else:
            candidates = roots.keys() & set(r["owner"].split("|"))
            require(len(candidates) == 1, "unresolved parent " + k)
            result[k] = (next(iter(candidates)), "context")
    return result


def enrich(graph, roots, owners, levels, cites, source):
    for key, (family, h) in sorted(roots.items()):
        require(
            cites.get(key) and "definition_witness" not in graph.nodes[key],
            "unsupported or repeated title",
        )
        graph.nodes[key]["definition_witness"] = dict(
            family=family, page=h.page, x=h.x, y=h.y, source=source, title=h.label
        )
    for key, (owner, method) in sorted(owners.items()):
        require(cites.get(key) and cites.get(owner), "missing evidence")
        if key != owner:
            graph.edges.append(
                dict(subject=key, predicate="evidence_for", object=owner, basis=method)
            )
        else:
            graph.nodes[key]["own_evidence"] = True
    for label, records in sorted(levels.items()):
        job = label.lower()
        table = job + "_progression"
        require(roots[job][0] == "class" and cites.get(table), "class table")
        if not any(
            e["subject"] == job and e["predicate"] == "uses_progression"
            for e in graph.edges
        ):
            graph.edges.append(
                dict(subject=job, predicate="uses_progression", object=table)
            )
        require(
            graph.links(job, "uses_progression") == {table}, "conflicting progression"
        )
        require(len(records) == len(graph.nodes[table]["rows"]) == 20, "level coverage")


def measure(graph):
    members = {}
    roots = {}
    for key, node in graph.nodes.items():
        if "definition_witness" in node:
            roots[key] = node["definition_witness"]["family"]
        if node.get("own_evidence"):
            members[key] = (key, "root")
    for edge in graph.edges:
        if edge["predicate"] == "evidence_for":
            k = edge["subject"]
            require(k not in members, "duplicate owner")
            members[k] = (edge["object"], edge["basis"])
    return roots, members
