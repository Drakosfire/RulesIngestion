import pytest
from semantic_lifting.damage import Damage
from semantic_lifting.grant_clauses import clauses
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def sample():
    attrs = dict(condition="opaque", ends="spell_end")
    nodes = dict(
        root=dict(kind="Spell", level=1, range="Touch"),
        owner=dict(mechanics=attrs),
        spell_higher_slot_level=dict(
            mechanics=dict(scope="this_casting", effective_level_source="slot_level")
        ),
    )
    edges = [
        dict(subject="root", predicate="has_rule", object="owner"),
        dict(
            subject="owner",
            predicate="uses_concept",
            object="concept",
            role="target_condition",
        ),
        dict(
            subject="owner", predicate="uses_concept", object="spell_higher_slot_level"
        ),
    ]
    edges.extend(
        dict(subject=k, predicate="supported_by", object="unit") for k in nodes
    )
    return (
        Damage(Slice(nodes, edges, {"unit": {}}), {}),
        dict(recipient="selected", maintains="rule"),
        attrs,
    )


@pytest.mark.parametrize("scale", [False, True])
@pytest.mark.parametrize("trigger", [False, True])
def test_combination(scale, trigger):
    route, roles, fields = sample()
    if scale:
        roles.update(capacity="slot")
        fields.update(base_targets=2, base_slot=1, extra_targets_per_slot=2)
    if trigger:
        roles.update(
            release=dict(timing="after", scope="cast", triggers=["deals_damage"])
        )
        fields.update(end_events=["deals_damage"])
    spec = clauses(route, "root", "owner", roles, fields)
    assert ("capacity" in spec) == scale and ("release" in spec) == trigger
    for field in fields:
        with pytest.raises(Review):
            clauses(
                route,
                "root",
                "owner",
                roles,
                {k: v for k, v in fields.items() if k != field},
            )
    with pytest.raises(Review):
        clauses(route, "root", "owner", roles, dict(fields, another=True))
    route.g.edges.append(route.g.edges[1])
    with pytest.raises(Review):
        clauses(route, "root", "owner", roles, fields)
