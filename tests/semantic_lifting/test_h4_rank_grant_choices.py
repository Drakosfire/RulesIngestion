from pathlib import Path
import json

import pytest

from semantic_lifting.rank_grant_choices import grants, verify_edges
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def crew():
    nodes = dict(
        specialty={},
        rig=dict(name="Rig", definition_witness=dict(family="tool")),
        pilot=dict(
            class_level=2,
            mechanics=dict(schedule={"2": 1, "4": 1}, stations=["Nav", "Radio"]),
        ),
        envoy=dict(definition_witness=dict(family="species", title="Envoy")),
        liaison=dict(mechanics=dict(picks=1)),
    )
    g = Slice(
        nodes,
        [dict(subject=k, predicate="supported_by", object="page") for k in nodes],
        {"page": {}},
    )
    g.edges.append(dict(subject="liaison", predicate="uses_concept", object="envoy"))
    policy = dict(
        root="specialty",
        factor=3,
        variants={},
        grants=dict(
            pilot=dict(type="upgrade", by_rank=["schedule"], domain=["stations"]),
            liaison=dict(type="lineage", count=["picks"], domain="any"),
        ),
    )
    core = dict(
        skills=dict(
            comms=dict(label="Radio"), bridge=dict(label="Nav"), deck=dict(label="Deck")
        )
    )
    branches = dict(
        crew=dict(
            branches={"flight": "Flight"},
            definitions={
                "slot": dict(
                    owner="flight", refs=["pilot"], title="Flight Deck", rank=2
                )
            },
            entries=[dict(anchors=["slot"], rank=i) for i in [2, 4]],
        )
    )
    return g, policy, core, branches


def test_qualified_repeated_selection():
    g, policy, core, branches = crew()
    edges, port = grants(g, policy, core, branches)
    assert port["factor"] == 3
    assert port["offers"]["pilot"] == dict(
        track="crew",
        owner="flight",
        anchor="slot",
        label="Flight Deck",
        kind="upgrade",
        awards=[dict(rank=2, count=1), dict(rank=4, count=1)],
        allowed=["bridge", "comms"],
    )
    assert port["offers"]["liaison"]["owner"] == "envoy"
    assert port["tools"] == {"rig": "Rig"}
    g.edges.extend(edges)
    verify_edges(g, list(reversed(edges)))
    g.nodes["rig"]["name"] = "Rig II"
    with pytest.raises(Review):
        verify_edges(g, grants(g, policy, core, branches)[0])


@pytest.mark.parametrize(
    "change",
    [
        lambda g, p, c, b: g.edges.pop(),
        lambda g, p, c, b: g.edges.pop(0),
        lambda g, p, c, b: b["crew"]["entries"].pop(),
        lambda g, p, c, b: b["crew"]["branches"].clear(),
        lambda g, p, c, b: b.update(extra=b["crew"]),
        lambda g, p, c, b: g.nodes["pilot"]["mechanics"].update(stations=["Unknown"]),
        lambda g, p, c, b: g.nodes["pilot"]["mechanics"].update(
            stations=["Nav", "Nav"]
        ),
        lambda g, p, c, b: g.nodes["pilot"]["mechanics"]["schedule"].update(
            {"2": True}
        ),
        lambda g, p, c, b: p["grants"]["pilot"].update(count=2),
        lambda g, p, c, b: p["grants"]["pilot"].update(domain="mixed"),
        lambda g, p, c, b: p.update(factor=1),
        lambda g, p, c, b: g.nodes["rig"].update(variants="Select one"),
    ],
)
def test_ambiguity_or_incomplete_award(change):
    args = crew()
    change(*args)
    with pytest.raises(Review):
        grants(*args)


def test_reconciliation():
    folder = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_grant_choices"
    )
    result = json.loads((folder / "summary.json").read_text())
    assert result["stats"] == dict(
        prior=174,
        sources=10,
        occurrences=12,
        skills=18,
        tools=37,
        transfers=8,
        invalid=35,
    )
    assert len(result["sources"]) == len(set(result["sources"]))
    assert set(json.loads((folder / "roles.json").read_text())["grants"]) <= set(
        result["sources"]
    )
