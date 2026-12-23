import csv
import json

import pytest

from scripts.poison_projection import DATA, amend, check_gain, portfolio, verify_matrix
from semantic_lifting.reviewed import Review, digest


def test_reviewed_delta_reconstructs_full_result(tmp_path):
    parent = portfolio.DATA / "projection.csv"
    assert (
        digest(parent.read_bytes())
        == json.loads((DATA / "plan.json").read_text())["freeze"]["baseline_matrix"]
    )
    with (DATA / "gain.csv").open() as f:
        (gain,) = csv.DictReader(f)
    assert (gain["status"], gain["control"], gain["attack_catalog"]) == (
        "attack",
        "new",
        "0",
    )
    with parent.open() as f:
        rows = list(csv.DictReader(f))
    candidate = tmp_path / "projection.csv"
    with candidate.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(gain if r["spell"] == gain["spell"] else r for r in rows)
    verify_matrix(parent, candidate)
    assert (
        digest(candidate.read_bytes())
        == "960356577fc724ad2523188f7994986207ea5b9b2ed258d48f83386895797314"
    )


@pytest.mark.parametrize("missing", ["has_rule", "supported_by"])
def test_new_rule_needs_owner_and_support(missing):
    part = {"nodes": [{"id": "a"}], "edges": [], "evidence": {"x": {"id": "ref"}}}
    edges = [
        {"subject": "a", "predicate": "has_rule", "object": "b"},
        {"subject": "b", "predicate": "supported_by", "object": "ref"},
    ]
    patch = {
        "nodes": [],
        "insert": [{"id": "b", "type": "Rule"}],
        "edges": [e for e in edges if e["predicate"] != missing],
    }
    with pytest.raises(Review, match="unowned|unsupported"):
        amend(part, patch)


def test_reject_overwrites_and_unexpected_deltas():
    with pytest.raises(Review, match="overwrite"):
        amend(
            {"nodes": [{"id": "x", "value": 1}]}, {"nodes": [{"id": "x", "value": 2}]}
        )
    with pytest.raises(Review, match="unexpected delta"):
        check_gain({"other": ({}, {})}, {"other": ({"attack": {}}, {})})
