import pytest
from semantic_lifting.rank_instance_lifecycle import lower, witness
from semantic_lifting.reviewed import Slice, Review


def fixture():
    values = {
        "interval": dict(duration=12, minimum=2),
        "interrupt": dict(events=["distress", "break"]),
        "begin": dict(
            contact=True, exclusive=True, distinct=True, fail_on_interrupt=True
        ),
        "inspect": dict(reveals_block=False),
        "release": dict(focused=True, blocked=True),
        "terminate": dict(distance=50, hours=2, death=True, prerequisite=True),
        "replace": dict(event="reassigned"),
        "block": {},
    }
    ids = {k: "house-" + k for k in values}
    targets = dict(
        interval="pause",
        interrupt="pause",
        begin="oath",
        inspect="pause",
        terminate="oath",
        replace="oath",
        release="oath",
        block=ids["release"],
    )
    nodes = {"oath": {}, "pause": {}}
    terms = []
    links = []
    for k, v in values.items():
        terms.append(
            dict(
                subject=ids[k],
                predicate="instance_term",
                object=targets[k],
                role=k,
                fields={f: "a_" + f for f in v},
            )
        )
        nodes[ids[k]] = dict(mechanics={"a_" + f: n for f, n in v.items()})
        links.append((k, targets[k]))
    links.extend(
        [
            ("begin", "pause"),
            ("begin", ids["inspect"]),
            ("release", "pause"),
            ("release", ids["begin"]),
            ("terminate", ids["release"]),
            ("terminate", ids["replace"]),
            ("replace", ids["terminate"]),
        ]
    )
    edges = [dict(subject=ids[k], predicate="uses_concept", object=o) for k, o in links]
    units = {k: "u" + k for k in nodes}
    edges.extend(dict(subject=k, predicate="supported_by", object=k) for k in nodes)
    g = Slice(nodes, edges + terms, units)
    g.edges.append(
        dict(
            subject="oath",
            predicate="instance_lifecycle",
            object="pause",
            witness=witness(g, units, terms),
        )
    )
    return g, units


def test_other_clocks_and_independent_exits():
    g, u = fixture()
    port = lower(g, u, "oath")
    assert port["interval"] == dict(
        minutes=12, minimum_start=2, interruptions=["break", "distress"]
    )
    assert port["end"]["separation"] == dict(over_feet=50, at_least_minutes=120)
    assert port["end"]["replacement"] == "reassigned"
    g.edges.reverse()
    assert lower(g, u, "oath") == port


@pytest.mark.parametrize(
    "role,key,value",
    [
        ("interval", "minimum", True),
        ("interval", "duration", 0),
        ("interrupt", "events", ["one", "one"]),
        ("begin", "contact", 1),
        ("inspect", "reveals_block", True),
        ("release", "blocked", False),
        ("terminate", "hours", 1.5),
        ("replace", "event", ""),
    ],
)
def test_unsupported_even_with_new_witness(role, key, value):
    g, u = fixture()
    g.nodes["house-" + role]["mechanics"]["a_" + key] = value
    g.edges[-1]["witness"] = witness(
        g, u, [e for e in g.edges if e["predicate"] == "instance_term"]
    )
    with pytest.raises(Review):
        lower(g, u, "oath")


def test_missing_reciprocal_edge():
    g, u = fixture()
    g.edges = [
        e
        for e in g.edges
        if not (e["subject"] == "house-replace" and e["object"] == "house-terminate")
    ]
    with pytest.raises(Review, match="join"):
        lower(g, u, "oath")
