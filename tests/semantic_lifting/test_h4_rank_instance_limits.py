"""Exercise the limit roles with a second vocabulary, owner and quantities."""

import pytest
from semantic_lifting.rank_instance_limits import lower, witness
from semantic_lifting.reviewed import Review, Slice


def contract(total=6, copies=2, boost=8, exception=True):
    nodes = dict(
        crew=dict(mechanics=dict(room=total, per_design=copies)),
        roster={},
        charter=dict(mechanics=dict(expanded=boost), class_level=5),
    )
    units = {k: "text " + k for k in nodes}
    links = [dict(subject=k, predicate="supported_by", object=k) for k in nodes]
    links.extend(
        [
            dict(subject="crew", predicate="uses_concept", object="roster"),
            dict(subject="charter", predicate="uses_concept", object="guild"),
            dict(
                subject="charter",
                predicate="feature_evidence_for",
                object="guild",
                rank=5,
                anchor="seal",
            ),
            dict(
                subject="boat", predicate="item_requirement_evidence", object="roster"
            ),
        ]
    )
    g = Slice(nodes, links, units)
    base = dict(
        subject="crew",
        predicate="instance_limits",
        object="roster",
        total="room",
        per_definition="per_design",
    )
    changes = (
        [
            dict(
                subject="charter",
                predicate="instance_limit_override",
                object="crew",
                total="expanded",
            )
        ]
        if exception
        else []
    )
    base["witness"] = witness(g, units, base, changes)
    links.extend([base, *changes])
    profile = dict(
        branches={"guild": "Guild"},
        definitions=dict(seal=dict(owner="guild", refs=["charter"], rank=5)),
    )
    ranks = dict(branches=dict(seafarer=profile))
    recipients = dict(
        boat=dict(state="required", evidence="seal"),
        stone=dict(state="no_header_requirement", evidence="other"),
    )
    return g, units, ranks, recipients


def test_alternate_vocabulary_and_independent_dimensions():
    args = contract()
    port = lower(*args)
    assert (port["total"], port["per_definition"]) == (6, 2)
    assert port["bindings"] == dict(boat="seal")
    assert port["overrides"] == [
        dict(
            source="charter",
            track="seafarer",
            branch="guild",
            rank=5,
            anchor="seal",
            total=8,
        )
    ]
    args[0].edges.reverse()
    assert lower(*args) == port
    assert lower(*contract(exception=False))["overrides"] == []


@pytest.mark.parametrize(
    "values",
    [
        dict(total=True),
        dict(copies=False),
        dict(copies=0),
        dict(copies=7),
        dict(boost=5),
        dict(boost=8.0),
        dict(total="6"),
    ],
)
def test_refuse_invalid_quantities_even_when_declared(values):
    with pytest.raises(Review):
        lower(*contract(**values))


@pytest.mark.parametrize(
    "field,bad", [("rank", 6), ("owner", "captain"), ("refs", ["wrong"])]
)
def test_require_exact_branch_origin(field, bad):
    args = contract()
    args[2]["branches"]["seafarer"]["definitions"]["seal"][field] = bad
    with pytest.raises(Review):
        lower(*args)
