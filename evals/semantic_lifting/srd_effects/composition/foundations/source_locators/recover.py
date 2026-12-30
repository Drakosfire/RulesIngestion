"""Validate physical provenance independently of runtime rule support."""

import re
from semantic_lifting.reviewed import digest, require


def normalized(t):
    return re.sub(r"\s+", " ", t).strip()


def verify(ref, record, edition, read):
    page = record["pdf_page"]
    require(
        record["kind"] == "direct_pdf_anchor" and type(page) is int and page > 0,
        "invalid locator",
    )
    text = normalized(record["text_anchor"])
    require(
        text and ref == f"pdf:{edition}:{page}:" + digest(text.encode()),
        "anchor identity",
    )
    require(normalized(read(page)).count(text) == 1, "anchor not unique")


def resolve(graph, report, delta, read):
    source = report["source"]["sha256"]
    pairs = {
        (item["node"]["id"], s["evidence_id"], s["pdf_page"])
        for item in report["claims"]
        for s in item["support"]
    }
    staged = []
    validated = 0
    for k, rows in sorted(delta.items()):
        for row in rows:
            ref = row["reference"]
            if row["disposition"] == "different subject":
                continue
            detail = report["evidence"][ref]
            require(
                k in graph.nodes and (k, ref, detail["pdf_page"]) in pairs,
                "subject binding",
            )
            verify(ref, detail, source, read)
            validated += 1
            require(ref not in graph.links(k, "supported_by"), "already direct")
            if row["disposition"] == "locator":
                require(ref in graph.links(k, "located_by"), "missing existing locator")
                continue
            require(
                row["disposition"] == "missing"
                and ref not in graph.links(k, "located_by"),
                "repeated repair",
            )
            staged.append(dict(subject=k, predicate="located_by", object=ref))
    require(
        len({(e["subject"], e["object"]) for e in staged}) == len(staged),
        "duplicate binding",
    )
    return validated, staged
