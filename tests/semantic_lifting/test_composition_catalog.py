import csv
import json
from collections import Counter

from scripts.closure_catalog import RESULTS, read


def test_composition_portfolio():
    with (RESULTS / "composition.csv").open() as f:
        data = list(csv.DictReader(f))
    rows = {r["spell"]: r for r in data}
    assert len(rows) == len(data) == 339
    assert Counter(r["status"] for r in data) == dict(
        constructed=51, partial=1, held=287
    )
    for r in read("current"):
        x = rows[r["spell"]]
        assert r["status"] == x["baseline"]
        assert (len(x["program_sha256"]) == 64) == (x["status"] == "constructed")
        if x["arm"] == "control":
            assert (r["status"], x["status"]) == ("held", "constructed")
        else:
            assert r["status"] == x["status"]


def test_frozen_arms():
    with (RESULTS / "closure.csv").open() as f:
        cohort = {r["spell"] for r in csv.DictReader(f) if r["review"] == "composition"}
    with (RESULTS / "composition.csv").open() as f:
        data = list(csv.DictReader(f))
    assert {r["spell"] for r in data if r["arm"]} == cohort
    transfers = [r for r in data if r["arm"] == "transfer"]
    assert len(transfers) == 36
    assert sum(r["arm"] == "control" for r in data) == 5
    assert all(
        r["before"]
        and r["after"]
        and r["review_gap"]
        and r["opaque"] == r["status"] == "held"
        for r in transfers
    )
    assert sum(r["before"] != r["after"] for r in transfers) == 35
    labels = Counter(r["after"].split(":")[0].split(" spell_")[0] for r in transfers)
    assert labels == {
        "unsupported or missing roles": 11,
        "trigger terms": 7,
        "range": 5,
        "range conflict": 5,
        "unknown consequence": 3,
        "missing mechanics": 3,
        "unsupported": 2,
    }
    roles = json.loads(
        (RESULTS.parent.parent / "composition/treatment.json").read_text()
    )["semantics"]
    attempted = {
        k: v for r in transfers for k, v in json.loads(r["attempted_roles"]).items()
    }
    assert attempted == roles and len(roles) == 55
