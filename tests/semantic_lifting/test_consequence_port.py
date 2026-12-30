from types import SimpleNamespace
import pytest
from semantic_lifting.shared_terms import attach, compile_port
from semantic_lifting.reviewed import Review


def test_require_source_graph():
    g = SimpleNamespace(
        nodes={"station": {"rate": 2}, "tank": {}},
        evidence={"a": {}},
        edges=[
            dict(predicate="supported_by", subject=k, object="a")
            for k in ["station", "tank"]
        ],
    )
    attach(
        g,
        {
            "refill": dict(
                sources=["tank", "station"],
                inputs={"turns": [1, 3]},
                steps=[["gain", ["mul", "$turns", "#station.rate"]]],
                outputs=["gain"],
            )
        },
    )
    p = compile_port(g)
    assert p["ports"]["consequences"]["refill"]["steps"][0][1][2] == ["literal", 2]
    g.nodes["station"]["rate"] = 3
    assert p != compile_port(g)
    for i in range(len(g.edges)):
        edge = g.edges.pop(i)
        with pytest.raises(Review):
            compile_port(g)
        g.edges.insert(i, edge)
