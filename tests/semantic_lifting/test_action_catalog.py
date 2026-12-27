import csv
from collections import Counter

from scripts.closure_catalog import RESULTS, read


def test_separate_route_from_cumulative_results():
    with (RESULTS / "actions.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({r["spell"] for r in rows}) == 339
    assert Counter(r["status"] for r in rows) == dict(
        constructed=55, partial=2, held=282
    )
    assert Counter(r["linked_action"] for r in rows) == dict(
        complete=9, component=1, outside=329
    )
    assert all(bool(r["remaining"]) == (r["status"] != "constructed") for r in rows)
    assert all(
        bool(r["linked_sha256"]) == (r["linked_action"] != "outside") for r in rows
    )
    gains = {
        r["spell"]
        for r in rows
        if r["linked_action"] == "complete" and r["evidence"] == "action_links"
    }
    assert gains == {"spell_vampiric_touch"}
    held = {r["spell"] for r in rows if r["status"] == "held"}
    attacks = {
        r["spell"] for r in read("current") if "A" in r["codes"] and r["spell"] in held
    }
    lines = (RESULTS.parent / "attack-gaps.psv").read_text().splitlines()
    assert {"spell_" + s.split("|")[0] for s in lines} == attacks
