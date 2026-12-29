import pytest
from semantic_lifting.srd_program import Slice
from semantic_lifting.ordinary import attach, compile_actions
from semantic_lifting.reviewed import Review, digest, canonical


def fixture():
    nodes = {
        "menu": {},
        "budget": {},
        "step": {"label": "Disengage"},
        "run": {"label": "Dash"},
        "d20_compare": {"success_operator": "gte"},
        "glossary_advantage_cancellation": {"mechanics": {"opposed_mode": "normal"}},
        "effect": {
            "mechanics": {
                "movement_provokes_for_rest_of_turn": False,
                "disengage_window": "rest_of_turn",
            }
        },
        "talent": {
            "mechanics": dict(
                action="Bonus Action",
                requires_own_turn=True,
                max_choices=1,
                choices=["Dash", "Disengage"],
            )
        },
    }
    edges = [dict(subject=k, predicate="supported_by", object="x") for k in nodes]
    for a, b in (
        ("budget", "action"),
        ("menu", "budget"),
        ("menu", "action"),
        ("menu", "step"),
        ("menu", "run"),
        ("talent", "step"),
        ("talent", "run"),
    ):
        edges.append(
            dict(
                subject=a,
                object=b,
                predicate="uses_concept",
                role="listed_action" if b in ("run", "step") and a == "menu" else "",
            )
        )
    g = Slice(nodes, edges, {"x": {}})
    attach(
        g,
        dict(
            menu="menu",
            clock="budget",
            checks=["d20_compare", "glossary_advantage_cancellation"],
            rules={"step": {"ward": ["effect"]}, "run": {"extend": ["budget"]}},
            incidental={},
            costs={},
            qualifiers={},
        ),
    )
    return g


def build(g):
    p = dict(
        ports=dict(
            activate=dict(
                budget="bonus", effects=[dict(kind="nonprovoking", until="turn_end")]
            )
        ),
        held=[],
    )
    pin = digest(canonical(p))
    return compile_actions(
        g,
        "menu",
        dict(ports=dict(economy=dict(operations={})), proof="policy"),
        {"talent.step": dict(program=p, digest=pin)},
        {"talent.step": dict(action="step", digest=pin)},
    )


def test_alternate_cost_reuses_roots_and_follows_data():
    g = fixture()
    port = build(g)["ports"]["standard"]
    assert port["roots"] == port["alternatives"]["talent.step"] == ["run", "step"]
    g.nodes["talent"]["mechanics"]["choices"] = ["Disengage"]
    g.edges = [
        e for e in g.edges if not (e["subject"] == "talent" and e["object"] == "run")
    ]
    assert build(g)["ports"]["standard"]["alternatives"]["talent.step"] == ["step"]


@pytest.mark.parametrize(
    "role", ["provider.ward", "form", "listed_action", "supported_by"]
)
def test_missing_edge(role):
    g = fixture()
    g.edges = [e for e in g.edges if e.get("role", e["predicate"]) != role]
    with pytest.raises(Review):
        build(g)


@pytest.mark.parametrize("field", ["trigger", "payment", "another_effect"])
def test_do_not_drop_obligations(field):
    g = fixture()
    g.nodes["talent"]["mechanics"][field] = True
    with pytest.raises(Review):
        build(g)
