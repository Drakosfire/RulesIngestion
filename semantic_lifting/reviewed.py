"""Compile a reviewed, versioned projection of an immutable graph. No scoring or execution."""

from hashlib import sha256
import json
from semantic_lifting.srd_program import Slice, require, Review


def canonical(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()


def digest(data):
    return sha256(data).hexdigest()


def load_graph(archive, profile):
    # Same archive and physical evidence checks as SL3, with the declared imports.
    manifest = json.loads(archive.read("release-manifest.json"))
    require(manifest["git_commit"] == profile["parent"], "parent revision")

    def verified(path):
        raw = archive.read(path)
        require(digest(raw) == manifest["sha256"][path], path)
        return json.loads(raw)

    joined = verified(
        "source/ingestion/"
        + manifest["replay_revision"]
        + "/joins/joined.evidence_units.json"
    )
    units = {u["unit_id"]: u for u in joined["units"]}
    g = Slice({}, [], {})
    for name in profile["imports"]:
        part = verified(f"rules_graph/srd-{name}-gold.json")
        require(part["source"]["sha256"] == manifest["pdf_sha256"], "edition")
        for n in part["nodes"]:
            require(
                g.nodes.setdefault(n["id"], n) == n, "conflicting identity " + n["id"]
            )
        g.edges.extend(part["edges"])
        for ref in part["evidence"].values():
            key = ref["id"]
            if key.startswith("pdf:"):
                continue
            unit = units[key]
            require(
                all(unit[k] == ref[k] for k in ("content_hash", "page_fingerprint")),
                key,
            )
            g.evidence[key] = {
                k: ref[k] for k in ("pdf_page", "page_fingerprint", "content_hash")
            }
    return g, manifest["pdf_sha256"]


def compile_route(graph, profile, route):
    refs = {}
    edges = []
    checks = {}
    values = {}

    def cite(node):
        ids = graph.links(node, "supported_by")
        require(
            node in graph.nodes and ids and ids <= graph.evidence.keys(),
            "unsupported " + node,
        )
        refs[node] = sorted(ids)

    def field(path):
        if ":" in path:
            node, role = path.split(":")
            cite(node)
            answer = graph.concept(node, role)
            require(answer in graph.nodes, "missing " + answer)
            edges.append([node, "uses_concept", answer, "role", role])
        else:
            node, *parts = path.split(".")
            cite(node)
            answer = graph.nodes[node]
            for k in parts:
                require(isinstance(answer, dict) and k in answer, "missing " + path)
                answer = answer[k]
        return answer

    steps = []
    seen = set()
    try:
        for section in (profile["shared"], route, profile["initial_save"]):
            for link in section.get("links", []):
                subj, pred, obj, *scope = link
                matches = {
                    e["object"]
                    for e in graph.edges
                    if e["subject"] == subj
                    and e["predicate"] == pred
                    and (not scope or e.get(scope[0]) == scope[1])
                }
                require(
                    obj in matches and (scope[:1] != ["role"] or matches == {obj}),
                    "ambiguous or missing " + str(link),
                )
                cite(subj if graph.links(subj, "supported_by") else obj)
                edges.append(link)
            for path, expected in section.get("requires", {}).items():
                checks[path] = field(path)
                require(
                    canonical(checks[path]) == canonical(expected),
                    "contradiction " + path,
                )
            for name, op, *args in section["steps"]:
                require(name not in seen, "duplicate operation")
                for arg in args:
                    if not isinstance(arg, str):
                        continue
                    if arg.startswith("$"):
                        values[arg[1:]] = field(arg[1:])
                    elif arg.startswith("@"):
                        require(arg[1:] in profile["inputs"], "undeclared input")
                    elif arg.startswith("%"):
                        require(arg[1:] in seen, "unbound result")
                seen.add(name)
                steps.append([name, op, *args])
        link = profile["initial_save"]["binds"]
        for k in ("provider", "recipient", "proficiency", "modifier"):
            cite(link[k])
        require(link["ability"] in seen, "unbound ability")
        require(
            all(
                any(path.startswith(link[k] + sep) for path in values)
                for k, sep in (
                    ("provider", "."),
                    ("recipient", ":"),
                    ("proficiency", "."),
                    ("modifier", "."),
                )
            ),
            "unbound formula",
        )
        hold = None
    except Review as e:
        hold = str(e)
        steps = []
    return dict(
        id=route["id"],
        steps=steps,
        values=values,
        checks=checks,
        edges=edges,
        proof=refs,
        hold=hold,
    )


def build(graph, profile, revision, pdf):
    require(
        profile["schema_version"] == "reviewed_bindings_v1"
        and profile["review"]["disposition"] == "approved",
        "review",
    )
    routes = [compile_route(graph, profile, r) for r in profile["routes"]]
    require(len({r["id"] for r in routes}) == len(routes) > 0, "grant IDs")
    used = {i for route in routes for ids in route["proof"].values() for i in ids}
    artifact = dict(
        schema_version="rules_formal_artifact_v2",
        rule_id=profile["rule_id"],
        rule_version=profile["rule_version"],
        ruleset_id=profile["ruleset_id"],
        inputs=profile["inputs"],
        decision=dict(routes=routes, binds=profile["initial_save"]["binds"]),
        evidence=dict(
            parent=profile["parent"],
            release=profile["release"],
            pdf=pdf,
            units={i: graph.evidence[i] for i in sorted(used)},
        ),
        compiler=dict(id="rulesingestion.reviewed.v2", revision=revision),
        review=profile["review"],
    )
    return dict(artifact, canonical_sha256=digest(canonical(artifact)))
