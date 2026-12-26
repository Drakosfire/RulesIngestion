import csv
from collections import Counter
from io import StringIO

import pytest

from scripts.closure_catalog import RESULTS, index, read, write


def test_saved_closure():
    stream = StringIO()
    write(stream)
    assert stream.getvalue().encode() == (RESULTS / "closure.csv").read_bytes()
    data = list(csv.DictReader(stream.getvalue().splitlines()))
    held = {r["spell"]: r for r in read("current") if r["status"] == "held"}
    assert len(data) == len(held) == 292
    assert {r["spell"] for r in data} == held.keys()
    assert Counter(r["review"] for r in data) == {
        "composition": 41, "capability": 180, "world": 67, "unresolved": 4
    }
    for r in data:
        for key in ("pages", "name", "planning_needs", "judgment", "paired_attack"):
            assert r[key] == held[r["spell"]][key]
    assert sum(bool(r["judgment"]) for r in data) == 74
    assert sum(bool(r["graph_review"]) for r in data) == 72
    assert sum(bool(r["mechanics_fields"]) for r in data) == 275
    assert sum(bool(r["paired_attack"]) for r in data) == 4
    assert sum(bool(r["weak_signal_codes"]) for r in data) == 225
    assert sum(not any(r[k] for k in ("judgment", "graph_review"))
               and r["review"] == "composition" for r in data) == 28


@pytest.mark.parametrize("notes", [
    [], ["C life|a a|same"], ["C life|b|extra"], ["C life|a| "],
    ["C unknown|a|wrong"], ["G life|a|unproved unlock"],
])
def test_reject_review_drift(notes):
    with pytest.raises(ValueError):
        index(notes, {"spell_a"})
