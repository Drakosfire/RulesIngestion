import json
from pathlib import Path
import pytest

from semantic_lifting.rank_joining import bind, verify
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def voyage():
    nodes = dict(
        protocol={},
        dock={},
        crews={},
        pilot={},
        engineer={},
        apprentice=dict(mechanics=dict(units=2)),
        permit={},
    )
    edges = [dict(subject=k, predicate="supported_by", object="page") for k in nodes]
    edges.extend(
        [
            dict(
                subject="dock",
                predicate="training_basis",
                role="later",
                object="protocol",
            ),
            dict(subject="pilot", predicate="entry_source", object="apprentice"),
            dict(subject="engineer", predicate="entry_source", object="crews"),
            dict(
                subject="dock",
                predicate="grant_dimension",
                object="permit",
                values=dict(seal="Seal"),
            ),
        ]
    )
    g = Slice(nodes, edges, {"page": {}})
    core = dict(
        choices={
            k: dict(source="dock", allowed=["n", "e", "w"], count=3)
            for k in ("pilot", "engineer")
        }
    )
    grants = dict(offers={}, tools=dict(seal="Seal"))
    roles = dict(
        apprentice=dict(
            nav=dict(domain="initial", count="units", label="Plot"),
            id=dict(domain="permit", count="fixed", label="License"),
        ),
        crews={},
    )
    return g, core, grants, roles


def test_unrelated_rules():
    g, core, grants, roles = voyage()
    terms, port = bind(g, core, grants, roles)
    g.edges.extend(reversed(terms))
    assert verify(g, core, grants) == (terms, port)
    assert port["sources"] == dict(pilot="apprentice", engineer="crews")
    assert port["offers"]["apprentice/nav"]["awards"] == [dict(rank=1, count=2)]
    assert port["offers"]["apprentice/id"]["fixed"]


@pytest.mark.parametrize(
    "change",
    [
        lambda g, c, p, r: r.pop("crews"),
        lambda g, c, p, r: r.update(extra={}),
        lambda g, c, p, r: g.nodes["apprentice"]["mechanics"].update(units=True),
        lambda g, c, p, r: r["apprentice"]["id"].update(domain="initial"),
        lambda g, c, p, r: r["apprentice"]["nav"].update(count="unknown"),
        lambda g, c, p, r: p["offers"].update({"apprentice/id": {}}),
        lambda g, c, p, r: p["tools"].clear(),
        lambda g, c, p, r: g.evidence.clear(),
    ],
)
def test_unreviewed_or_incomplete(change):
    args = voyage()
    change(*args)
    with pytest.raises(Review):
        bind(*args)


def test_reject_changed_source():
    g, c, p, r = voyage()
    g.edges.extend(bind(g, c, p, r)[0])
    g.nodes["apprentice"]["mechanics"]["units"] = 1
    with pytest.raises(Review):
        verify(g, c, p)


def test_reconciliation():
    here = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_joining_training"
    )
    data = json.loads((here / "summary.json").read_text())
    assert data["stats"] == dict(
        prior=174, tracks=12, offers=5, choices=47, controls=2, transfer=10, refused=34
    )
    assert set(json.loads((here / "roles.json").read_text())) <= set(data["sources"])
