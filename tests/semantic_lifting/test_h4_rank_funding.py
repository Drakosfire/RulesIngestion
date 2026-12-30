from pathlib import Path
import json
import pytest
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review
from semantic_lifting.rank_funding import binding


def local():
    edge = dict(
        subject="repair",
        terms=dict(
            job="Pilot", table="log", stockLink="tank", benefits=["healing_addends"]
        ),
    )
    g = Slice(
        {
            "repair": {"mechanics": {"healing_addends": ["d6", "pilot_level"]}},
            "energy": {"mechanics": {"column": "Fuel"}},
        },
        [
            dict(subject="repair", predicate="evidence_for", object="pilot"),
            dict(
                subject="repair", predicate="uses_concept", object="energy", role="tank"
            ),
        ],
        {},
    )
    port = dict(
        allowances={"energy": dict(owner="pilot", rank=1, column="Fuel")},
        tracks={"pilot": dict(table="log", rows=[{"Fuel": "4"}])},
    )
    funding = dict(
        accounts={"energy": dict(capacity=4)},
        choices={
            "move": dict(
                sources=["repair"], pool="energy", effect=dict(kind="heal", add=1)
            )
        },
    )
    return g, port, edge, funding


def test_quantity_owned_by_track():
    inputs = local()
    assert binding(*inputs) == (
        "energy",
        dict(source="repair", basis="limit", benefit="rank_add"),
    )


@pytest.mark.parametrize(
    "field",
    ["ambiguous", "title", "amount", "duplicate", "authority", "untyped", "axis"],
)
def test_reject(field):
    g, p, e, f = local()
    route = f["choices"]["move"]
    if field == "ambiguous":
        route["sources"].append("other")
    if field == "title":
        e["terms"]["job"] = "Mechanic"
    if field == "amount":
        route["effect"]["add"] = True
    if field == "duplicate":
        f["choices"]["move2"] = route
    if field == "authority":
        g.edges.pop(0)
    if field == "untyped":
        e["terms"]["benefits"] = []
    if field == "axis":
        e["terms"]["stock"] = "something"
    with pytest.raises(Review):
        binding(g, p, e, f)


def test_total_amount_has_independent_witness():
    e = dict(
        subject="sprint",
        terms=dict(
            stock="uses_and_temporary_hp_source",
            benefits=["uses_and_temporary_hp_source"],
        ),
    )
    g = Slice(
        {
            "sprint": {
                "mechanics": {"uses_and_temporary_hp_source": "proficiency_bonus"}
            },
            "proficiency_table": {
                "mechanics": {"bands": [dict(max_level_or_cr=2, bonus=3)]}
            },
        },
        [
            dict(
                subject="rank", predicate="rank_basis", role="bonus", object="combined"
            ),
            dict(
                subject="sprint", predicate="uses_concept", object="proficiency_bonus"
            ),
            dict(
                subject="proficiency_table",
                predicate="uses_concept",
                object="proficiency_bonus",
            ),
            dict(subject="sprint", predicate="uses_concept", object="combined"),
        ],
        {},
    )
    p = dict(levels=[dict(bonus=3), dict(bonus=3)])
    f = dict(
        accounts={"sprint": dict(capacity=3)},
        choices={
            "move": dict(
                sources=["sprint"],
                pool="sprint",
                effect=dict(kind="bundle", effects=[dict(kind="temporary", amount=3)]),
            )
        },
    )
    assert binding(g, p, e, f) == (
        "sprint",
        dict(source="sprint", basis="bonus", benefit="bonus_temporary"),
    )
    g.edges.pop()
    with pytest.raises(Review):
        binding(g, p, e, f)


def test_release():
    data = json.loads(
        Path(
            "evals/semantic_lifting/srd_effects/composition/foundations/rank_funding/summary.json"
        ).read_text()
    )
    assert data["stats"] == dict(
        accounts=5,
        actions=174,
        benefits=2,
        controls=2,
        paired=25080,
        prior=1,
        refused=10,
        routes=18,
        single=240,
        sources=8,
        transfer=3,
    )
    assert len(data["bindings"]) == 5 and len(data["trace"]) == 64
