"""Optional DungeonMind vNext adapter. No application or domain imports in the core."""


def verify_records(graph, *, audience):
    from dungeonmind.application.vnext.builder import (
        DecodedKnowledgeContent,
        validate_record_graph,
    )
    from dungeonmind.contracts.vnext.domain import (
        Entity,
        Assertion,
        AssertionV2,
        DomainContractDescriptor,
    )
    from dungeonmind.contracts.vnext.source import EvidenceRefV3

    DomainContractDescriptor.model_validate(graph["domain_contract"])
    schema = "dm_vnext_graph_v2" if audience else "dm_vnext_graph_v1"
    assertion = AssertionV2 if audience else Assertion
    content = DecodedKnowledgeContent(
        entities=[Entity.model_validate(e) for e in graph["entities"]],
        assertions=[assertion.model_validate(a) for a in graph["assertions"]],
        evidence=[
            EvidenceRefV3.model_validate(e) for e in graph["sources"]["evidence"]
        ],
        graph_schema=schema,
    )
    validate_record_graph(schema, content)
    return len(content.assertions)
