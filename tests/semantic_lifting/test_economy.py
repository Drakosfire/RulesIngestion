import json
from pathlib import Path
import pytest
from semantic_lifting import economy
from semantic_lifting.reviewed import Review

HERE = Path("evals/semantic_lifting/srd_effects/composition/economy")


def test_scoped_points_and_measured_units():
    port = json.loads((HERE / "points.json").read_text())
    built = economy.program(port)
    assert built["schema"] == "h4.action/1"
    assert built["held"] == []
    assert sorted(
        v["units"] for v in port["operations"].values() if "points" in v["pools"]
    ) == [1, 2, 3]
    assert port["pools"]["response"]["window"] == "round"
    assert port["operations"]["move"]["measured"]
    port["operations"]["pair"]["units"] = 1
    assert built["proof"] != economy.program(port)["proof"]


def test_incomplete_evidence_cannot_grant():
    class Graph:
        nodes = {economy.ROOT: {"claim": "An actor moves."}}

    with pytest.raises(Review):
        economy.bind(Graph())
