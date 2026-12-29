import pytest
from semantic_lifting.reviewed import Review
from semantic_lifting.feature_projection import derive
from semantic_lifting.srd_program import Slice


def fixture():
    nodes = {
        "root": dict(
            type="Rule",
            class_level=2,
            mechanics=dict(
                action="Bonus Action",
                choices=["Wait", "Disengage"],
                max_choices=1,
                requires_own_turn=True,
            ),
        ),
        "class": {},
        "table": {"rows": [["2", "Test"]]},
        "wait": {"label": "Wait"},
        "action_disengage": {"label": "Disengage"},
        "movement": {"mechanics": {"movement_provokes_for_rest_of_turn": False}},
        "bonus_action_grant": {"mechanics": {"requires_explicit_grant": True}},
    }
    edges = [dict(subject=k, predicate="supported_by", object="unit") for k in nodes]
    for a, b in [
        ("class", "table"),
        ("table", "root"),
        ("root", "wait"),
        ("root", "action_disengage"),
        ("movement", "action_disengage"),
    ]:
        edges.append(
            dict(
                subject=a,
                object=b,
                predicate="uses_concept",
                role="class_progression_context" if a == "class" else "",
            )
        )
    return Slice(nodes, edges, {})


def run(g):
    binding = {
        "class": "class",
        "title": "Example",
        "reference": "Example 1",
        "bodies": ["abc"],
    }
    badge = dict(label="Bonus Action", window="own")
    return derive(
        g,
        "root",
        binding,
        dict(ports=dict(economy=dict(pools=dict(bonus=badge))), proof="pin"),
    )


def test_derive_linked_option():
    outputs, readers = run(fixture())
    (k,) = outputs
    assert readers[k]["manual"] == ["Wait"]
    assert readers[k]["source"]["minimum"] == 2
    assert outputs[k]["program"]["ports"]["activate"]["effects"] == [
        {"kind": "nonprovoking", "until": "turn_end"}
    ]


@pytest.mark.parametrize("missing", ["class", "table", "root", "movement"])
def test_remove_dependency(missing):
    g = fixture()
    g.edges = [e for e in g.edges if e["subject"] != missing]
    try:
        grants, _ = run(g)
    except Review:
        return
    assert not grants


def test_no_partial_payment_or_trigger():
    for extra in (dict(trigger="after"), dict(point_cost=1)):
        g = fixture()
        g.nodes["root"]["mechanics"].update(extra)
        with pytest.raises(Review):
            run(g)
