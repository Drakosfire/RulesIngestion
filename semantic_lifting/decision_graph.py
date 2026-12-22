"""Verify the release and materialize a successor. Never export fixture sections."""

import json
from io import BytesIO
from zipfile import ZipFile

from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice


def project(raw, delta):
    require(
        delta["schema"] == "srd-graph-additions-v1" and delta["release"] == digest(raw),
        "release",
    )
    require(delta["review"]["disposition"] == "approved", "unreviewed graph")
    with ZipFile(BytesIO(raw)) as z:
        prefix, suffix = "rules_graph/srd-", "-gold.json"
        imports = sorted(
            path[len(prefix) : -len(suffix)]
            for path in z.namelist()
            if path.startswith(prefix) and path.endswith(suffix)
        )
        manifest = json.loads(z.read("release-manifest.json"))
        require(manifest["git_commit"] == delta["parent"], "revision")
        pdf = manifest["pdf_sha256"]

        def read(path):
            data = z.read(path)
            require(digest(data) == manifest["sha256"][path], path)
            return json.loads(data)

        joined = read(
            "source/ingestion/"
            + manifest["replay_revision"]
            + "/joins/joined.evidence_units.json"
        )
        units = {u["unit_id"]: u for u in joined["units"]}
        g = Slice({}, [], {})
        multi = set()
        for name in imports:
            part = read(prefix + name + suffix)
            require(part["source"]["sha256"] == pdf, "edition")
            for node in part["nodes"]:
                require(g.nodes.setdefault(node["id"], node) == node, node["id"])
            g.edges.extend(part["edges"])
            for ref in part["evidence"].values():
                key = ref["id"]
                if key.startswith("pdf:"):
                    continue
                u = units[key]
                require(u["content_hash"] == ref["content_hash"], "content " + key)
                if u["page_fingerprint"] != ref["page_fingerprint"]:
                    require(
                        ref["page_fingerprint"] in u["page_fingerprints"], "page " + key
                    )
                    multi.add(key)
                g.evidence.setdefault(
                    key,
                    {
                        k: ref[k]
                        for k in ("pdf_page", "page_fingerprint", "content_hash")
                    },
                )
    for key, attrs in delta["facts"].items():
        require(
            g.links(key, "supported_by") and not attrs.keys() & g.nodes[key].keys(), key
        )
        g.nodes[key].update(attrs)
    for subject, predicate, obj, *scope in delta["edges"]:
        require(
            subject in g.nodes and obj in g.nodes and len(scope) <= 1, "edge endpoint"
        )
        require(g.links(subject, "supported_by"), subject)
        edge = {"subject": subject, "predicate": predicate, "object": obj}
        if scope:
            edge["scope"] = scope[0]
        g.edges.append(edge)
    metadata = {
        k: delta[k] for k in ("parent", "release", "ruleset", "revision", "review")
    }
    return g, dict(
        metadata,
        pdf=pdf,
        successor=digest(canonical(delta)),
        members=len(imports),
        secondary_pages=sorted(multi),
    )
