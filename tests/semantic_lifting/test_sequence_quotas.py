"""Non-fantasy transfer with the same owner, payment and continuation checks."""
import pytest

from semantic_lifting.repeated_offers import Reader, extend
from tests.semantic_lifting.test_choice_offers import example


@pytest.mark.parametrize("issue", [
    None, "unknown", "missing", "boolean", "excess", "ambiguous", "foreign", "stale"
])
def test_station_mix(issue):
    graph, rows = example()
    node = graph.nodes["launch"]
    terms = node["mechanics"]
    terms.update(options=[["beam", "pulse", "beam"]], order="any")
    for edge in graph.edges:
        if edge.get("sequence_role") == "choice":
            edge["terms"] = {"count": 2 if edge["object"] == "beam" else 1}
            if edge["object"] == "pulse":
                if issue == "missing":
                    edge["terms"].clear()
                if issue == "boolean":
                    edge["terms"]["count"] = True
                if issue == "excess":
                    edge["terms"]["count"] = 2
    if issue == "unknown":
        terms.pop("order")
    if issue == "ambiguous":
        terms["options"].append(["pulse", "beam", "beam"])
    if issue == "foreign":
        terms["options"][0][1] = "page"
    if issue not in {"stale", "unknown", "ambiguous", "foreign"}:
        node["sequence_review"] = Reader(graph, {}).proof("launch")[0]
    holds = {}
    extend(graph, {}, "x", rows, holds)
    if issue:
        assert "launch" not in rows and holds["launch"]
    else:
        offer = rows["launch"]["program"]["ports"]["offer"]
        assert offer["sequence"]["quotas"] == {"beam": 2, "pulse": 1}
        assert offer["sequence"]["count"] == 3
        assert offer["cost"] == {"pool": "energy", "amount": 3}
