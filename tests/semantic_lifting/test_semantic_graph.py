import pytest
from semantic_graph import publish, reopen, pin


def fixture():
    return dict(
        space_id="space",
        domain_contract=dict(domain_id="world"),
        entities=[dict(entity_id="x")],
        assertions=[
            dict(
                assertion_id="a",
                subject_entity_id="x",
                predicate="world:next",
                value=dict(kind="entity_ref", entity_id="x"),
                metadata=dict(
                    visibility=dict(kind="public"),
                    temporal_scope=dict(kind="timeless"),
                    evidence_ref_ids=["s"],
                    domain_metadata=[],
                ),
            )
        ],
        sources=dict(evidence=[dict(evidence_ref_id="s")]),
    )


def test_complete_revision():
    g = fixture()
    raw = publish(g, profile="p")
    args = dict(expected=pin(raw), space="space", profile="p", domain="world")
    assert reopen(raw, **args, admit=lambda a: True) == g
    with pytest.raises(ValueError, match="unavailable"):
        reopen(raw, **args, admit=lambda a: False)
    with pytest.raises(ValueError, match="revision"):
        reopen(raw + b" ", **args, admit=lambda a: True)
    with pytest.raises(ValueError, match="identity"):
        reopen(raw, **dict(args, domain="other"), admit=lambda a: True)


@pytest.mark.parametrize("missing", ["evidence", "target", "duplicate"])
def test_identity_and_support(missing):
    g = fixture()
    if missing == "target":
        g["assertions"][0]["value"]["entity_id"] = "other"
    elif missing == "evidence":
        g["sources"]["evidence"] = []
    else:
        g["assertions"] *= 2
    with pytest.raises(ValueError):
        publish(g, profile="p")
