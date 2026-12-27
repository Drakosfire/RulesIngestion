"""Lossless offline projection of verified H4 slices into semantic_graph/v1."""

from collections import defaultdict
from semantic_graph import publish, reopen
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import Slice

SPACE = "h4:srd-research"
DOMAIN = "rules.knowledge"
PROFILE = "srd.gold/v1"
TRIPLE = {"subject", "predicate", "object"}
CONTRACT = dict(
    domain_id=DOMAIN,
    domain_revision="1",
    claim_modes=["gold:record"],
    domain_metadata_schemas=["gold:qualifiers", "gold:path"],
    source_annotation_schemas=["gold:unit"],
    admission_policy_id="gold.complete.v1",
)


def fields(value, path=()):
    if isinstance(value, dict) and value:
        for k, v in sorted(value.items()):
            yield from fields(v, (*path, k))
    else:
        yield list(path), value


def project_gold(g, units, *, release, overlays):
    support = defaultdict(set)
    for e in g.edges:
        if e["predicate"] == "supported_by":
            support[e["subject"]].add(e["object"])
    citations = set(g.evidence).union(*support.values())
    refs = []
    for key in sorted(citations):
        page = key.startswith("pdf:")
        require(page or key in g.evidence and key in units, "unresolved unit")
        refs.append(
            dict(
                schema_version="dm_evidence_ref_v3",
                evidence_ref_id=key,
                source_artifact_id=g.evidence.get(key, {}).get("artifact", "gold:srd"),
                source_revision_id=release,
                evidence_role="support",
                can_open_source=False,
                can_highlight_span=False,
                locator=key,
                domain_metadata=[]
                if page
                else [dict(schema="gold:unit", payload=g.evidence[key])],
            )
        )
    rows = []

    def add(identity, subject, predicate, value, metadata, refs):
        rows.append(
            dict(
                schema_version="dm_assertion_v2",
                assertion_id=identity,
                subject_entity_id=subject,
                predicate=predicate,
                value=value,
                metadata=dict(
                    scope=[],
                    visibility=dict(kind="public"),
                    epistemic_basis="asserted",
                    claim_mode="gold:record",
                    lifecycle="active",
                    explicit_release_allowed=False,
                    evidence_ref_ids=sorted(refs),
                    temporal_scope=dict(kind="timeless"),
                    domain_metadata=[metadata],
                ),
            )
        )

    for key, node in sorted(g.nodes.items()):
        require(node["id"] == key, "identity")
        for path, v in fields(node):
            if path == ["id"]:
                continue
            ref = path == ["semantics", "maintains"]
            value = (
                dict(kind="entity_ref", entity_id=v)
                if ref
                else dict(kind="literal", value=v)
            )
            add(
                "field:" + str(len(rows)),
                key,
                "gold:field",
                value,
                dict(schema="gold:path", payload=path),
                support[key],
            )
    for i, e in enumerate(g.edges):
        subject, predicate, obj = e["subject"], e["predicate"], e["object"]
        qualifiers = {k: v for k, v in e.items() if k not in TRIPLE}
        citation = predicate == "supported_by"
        value = (
            dict(kind="literal", value=obj)
            if citation or predicate == "located_by"
            else dict(kind="entity_ref", entity_id=obj)
        )
        # A citation belongs to its owner. Do not infer independent edge support.
        add(
            "edge:" + str(i),
            subject,
            "gold:" + predicate,
            value,
            dict(schema="gold:qualifiers", payload=qualifiers),
            [obj] if citation else [],
        )
    graph = dict(
        space_id=SPACE,
        domain_contract=CONTRACT,
        entities=[
            dict(schema_version="dm_entity_v1", entity_id=k) for k in sorted(g.nodes)
        ],
        assertions=rows,
        sources=dict(release=release, overlays=overlays, evidence=refs, units=units),
    )
    return publish(graph, profile=PROFILE)


def admitted(a):
    m = a["metadata"]
    return (
        m["lifecycle"] == "active"
        and m["visibility"] == {"kind": "public"}
        and not m["scope"]
        and m["temporal_scope"] == {"kind": "timeless"}
        and m["claim_mode"] == "gold:record"
        and m["epistemic_basis"] == "asserted"
    )


def read_gold(raw, expected, *, verify=None):
    doc = reopen(
        raw,
        expected=expected,
        space=SPACE,
        domain=DOMAIN,
        profile=PROFILE,
        admit=admitted,
    )
    require(doc["domain_contract"] == CONTRACT, "domain")
    if verify:
        verify(doc, audience=True)
    nodes = {e["entity_id"]: dict(id=e["entity_id"]) for e in doc["entities"]}
    edges = []
    src = doc["sources"]
    evidence = {}
    for ref in src["evidence"]:
        require(
            ref["source_revision_id"] == src["release"]
            and ref["evidence_role"] == "support",
            "source",
        )
        if ref["domain_metadata"]:
            evidence[ref["evidence_ref_id"]] = ref["domain_metadata"][0]["payload"]
    for a in doc["assertions"]:
        subject = a["subject_entity_id"]
        predicate = a["predicate"].removeprefix("gold:")
        (extra,) = a["metadata"]["domain_metadata"]
        value = a["value"]
        obj = value["entity_id"] if value["kind"] == "entity_ref" else value["value"]
        if predicate == "field":
            *parents, key = extra["payload"]
            dst = nodes[subject]
            for p in parents:
                dst = dst.setdefault(p, {})
            require(key not in dst, "ambiguous field")
            dst[key] = obj
        else:
            q = extra["payload"]
            require(not TRIPLE.intersection(q), "invalid qualifiers")
            edges.append(dict(subject=subject, predicate=predicate, object=obj, **q))
    graph = Slice(nodes, edges, evidence)
    # A revision must be in the image of the authorized producer. This also checks
    # source bindings, qualifiers, assertion identities and field paths.
    require(
        project_gold(
            graph, src["units"], release=src["release"], overlays=src["overlays"]
        )
        == raw,
        "projection drift",
    )
    return graph, src["units"]
