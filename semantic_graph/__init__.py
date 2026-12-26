"""Revision transport. Neither publication nor a digest grants permission to read."""

import json
import re
from hashlib import sha256

VERSION = "semantic_graph/v1"
TERM = re.compile(r"[a-z0-9]+(?:[._-][a-z0-9]+)*:[a-z0-9]+(?:[._-][a-z0-9]+)*")


def encode(obj):
    return json.dumps(
        obj, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode()


def pin(raw):
    return sha256(raw).hexdigest()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def _index(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        check(isinstance(key, str) and key.strip() and key not in result, field)
        result[key] = row
    return result


def validate(graph):
    """Preserve domain-specific records. Validate references before any filtering."""
    entities = _index(graph["entities"], "entity_id")
    assertions = _index(graph["assertions"], "assertion_id")
    evidence = _index(graph["sources"]["evidence"], "evidence_ref_id")
    for a in assertions.values():
        check(
            a["subject_entity_id"] in entities and TERM.fullmatch(a["predicate"]),
            "subject or predicate",
        )
        value = a["value"]
        field = {"entity_ref": "entity_id", "literal": "value", "term_ref": "term"}.get(
            value["kind"]
        )
        check(field and set(value) == {"kind", field}, "value kind")
        if field == "entity_id":
            check(value[field] in entities, "target")
        elif field == "term":
            check(TERM.fullmatch(value[field]), "term")
        m = a["metadata"]
        refs = m["evidence_ref_ids"]
        check(len(set(refs)) == len(refs) and set(refs) <= evidence.keys(), "support")
        check(
            m["visibility"]["kind"] in ("public", "labels_any", "labels_all")
            and m["temporal_scope"]["kind"]
            in ("timeless", "unknown", "utc_interval", "domain_ref"),
            "admission metadata",
        )
        _index(m["domain_metadata"], "schema")


def publish(graph, *, profile, parent=None):
    check(
        graph["space_id"].strip()
        and graph["domain_contract"]["domain_id"].strip()
        and profile.strip(),
        "identity",
    )
    if parent is not None:
        check(re.fullmatch("[0-9a-f]{64}", parent), "parent")
    validate(graph)
    return encode(dict(schema=VERSION, profile=profile, parent=parent, graph=graph))


def reopen(raw, *, expected, space, profile, domain, admit):
    """Validate an externally pinned complete dependency set. Never return a partial graph."""
    check(pin(raw) == expected, "revision")
    doc = json.loads(raw)
    g = doc["graph"]
    check(
        doc["schema"] == VERSION
        and doc["profile"] == profile
        and g["space_id"] == space
        and g["domain_contract"]["domain_id"] == domain,
        "identity",
    )
    check(publish(g, profile=profile, parent=doc["parent"]) == raw, "noncanonical")
    check(all(admit(a) is True for a in g["assertions"]), "unavailable revision")
    return g
