"""A one-way exchange is not reciprocal just because the schedules overlap."""

import pytest

from semantic_lifting.rank_payments import derive
from semantic_lifting.reviewed import Review, Slice


def example():
    nodes = dict(
        exchange=dict(
            mechanics=dict(
                required_features=["Battery", "Reserve"],
                cross_cast_pairs=[["Reserve", "Battery"]],
                requires_appropriate_slot_level=True,
                requires_prepared_spell=True,
            )
        ),
        amount=dict(
            mechanics=dict(
                requires_slot_at_least_spell_level=True, slots_spent_on_cast=1
            )
        ),
        cell={},
        bank={},
        charge={},
    )
    edges = []

    def link(key, p, target, **terms):
        edges.append(dict(subject=key, predicate=p, object=target, **terms))

    units = {"exchange": "Battery and Reserve", "cell": "Battery", "bank": "Reserve"}
    for k in units:
        link(k, "supported_by", k)
    for label, key, basis in [
        ("Battery", "cell", "charge"),
        ("Reserve", "bank", "amount"),
    ]:
        link("exchange", "uses_concept", key)
        link(basis, "uses_concept", "exchange")
        link("exchange", "payment_endpoint", key, feature=label, basis=basis)
    link("pilot", "pool_independent", "charge")
    link("cell", "uses_concept", "charge")
    link("charge", "uses_concept", "cell")
    link("amount", "uses_concept", "band")
    link("bank", "uses_concept", "band")
    return (
        Slice(nodes, edges, {}),
        units,
        dict(sources={"scout": {}, "engineer": {}}, independent={"pilot": {}}),
    )


def test_directed_payment():
    port, _ = derive(*example())
    assert port["routes"] == [dict(payer="Reserve", source="Battery")]
    assert port["groups"] == dict(
        Battery=dict(owners=["pilot"], independent=True),
        Reserve=dict(owners=["engineer", "scout"], independent=False),
    )


@pytest.mark.parametrize(
    "damage", ["cost", "feature", "source", "schedule", "pair", "owner"]
)
def test_unsupported(damage):
    g, units, pools = example()
    if damage == "cost":
        g.nodes["amount"]["mechanics"]["slots_spent_on_cast"] = True
    if damage == "feature":
        units["cell"] = "unrelated"
    if damage == "source":
        units["exchange"] = "Battery"
    if damage == "schedule":
        g.edges.pop()
    if damage == "pair":
        g.nodes["exchange"]["mechanics"]["cross_cast_pairs"] = [["Battery", "Battery"]]
    if damage == "owner":
        pools["independent"]["ghost"] = {}
    with pytest.raises(Review):
        derive(g, units, pools)
