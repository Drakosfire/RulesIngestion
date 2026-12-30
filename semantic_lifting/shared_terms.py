"""Compile declarative, cited relationships. No scenario, actor or clause IDs."""

from collections import defaultdict
from semantic_lifting.common_program import SCHEMA
from semantic_lifting.reviewed import require, canonical, digest

ROLE = "consequence_provider"


def attach(graph, definitions):
    for key, term in definitions.items():
        head, *deps = term["sources"]
        root = graph.nodes[head].setdefault("consequences", {})
        require(
            key not in root and len(set(term["sources"])) == len(term["sources"]), key
        )
        root[key] = term
        for provider in term["sources"]:
            require(provider in graph.nodes, provider)
            graph.edges.append(
                dict(
                    subject=head,
                    predicate="uses_concept",
                    object=provider,
                    role=ROLE,
                    term=key,
                )
            )


def expand(x, nodes, known):
    if isinstance(x, str):
        if x.startswith("#"):
            first, *path = x[1:].split(".")
            require(first in nodes and path, "unowned field " + x)
            v = nodes[first]
            for part in path:
                v = v[int(part)] if isinstance(v, list) else v[part]
            return ["literal", v]
        if x.startswith("$"):
            require(x[1:] in known, "unknown input " + x)
    if isinstance(x, list):
        require(bool(x), "empty operation")
        if x[0] == "literal":
            return x
        return [expand(v, nodes, known) for v in x]
    return x


def compile_port(graph):
    links = defaultdict(list)
    for e in graph.edges:
        if e.get("role") == ROLE:
            require(e["predicate"] == "uses_concept", "provider predicate")
            links[e["subject"], e["term"]].append(e["object"])
    refs = defaultdict(set)
    for e in graph.edges:
        if e["predicate"] == "supported_by":
            refs[e["subject"]].add(e["object"])
    result = {}
    for head, v in graph.nodes.items():
        for k, t in v.get("consequences", {}).items():
            require(
                k not in result
                and t["sources"][0] == head
                and sorted(links.pop((head, k), [])) == sorted(t["sources"]),
                "missing or duplicate provider " + k,
            )
            nodes = {
                s: {a: b for a, b in graph.nodes[s].items() if a != "consequences"}
                for s in t["sources"]
            }
            support = {s: sorted(refs[s]) for s in nodes}
            require(
                all(
                    v
                    and all(
                        ref in graph.evidence or ref.startswith("pdf:") for ref in v
                    )
                    for v in support.values()
                ),
                "uncited " + k,
            )
            known = set(t["inputs"])
            steps = []
            for name, x in t["steps"]:
                require(name and name not in known, "duplicate binding " + name)
                steps.append([name, expand(x, nodes, known)])
                if name != "?":
                    known.add(name)
            require(
                t["outputs"]
                and set(t["outputs"]) <= known
                and len(set(t["outputs"])) == len(t["outputs"]),
                k,
            )
            result[k] = dict(
                inputs=t["inputs"],
                steps=steps,
                outputs=t["outputs"],
                proof=digest(canonical([support, nodes, t])),
            )
    require(result and not links, "orphaned port")
    return dict(
        schema=SCHEMA,
        proof=digest(canonical(result)),
        held=[],
        ports=dict(consequences=result),
    )
