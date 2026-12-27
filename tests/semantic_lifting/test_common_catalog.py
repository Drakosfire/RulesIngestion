from collections import Counter
import csv
from scripts.closure_catalog import RESULTS


def test_complete_identity_and_evidence():
    def load(name):
        with (RESULTS / name).open() as f:
            rows = list(csv.DictReader(f))
        by_key = {row["spell"]: row for row in rows}
        assert len(rows) == len(by_key) == 339
        return by_key

    old, new = load("actions.csv"), load("common.csv")
    assert new.keys() == old.keys()
    complete = {k for k, v in new.items() if v["common"] == "complete"}
    assert complete == {k for k, v in old.items() if v["status"] == "constructed"}
    assert len(complete) == 55
    assert Counter(new[k]["entry"] for k in complete) == {
        "automatic": 17,
        "attack": 11,
        "save": 26,
        "attack save": 1,
    }
    for k, row in new.items():
        assert row["previous_linked"] == old[k]["linked_action"]
        assert (row["status"], row["remaining"]) == (
            old[k]["status"],
            old[k]["remaining"],
        )
        assert (
            bool(row["proof_sha256"])
            == bool(row["program_sha256"])
            == (row["common"] != "outside")
        )
        assert bool(int(row["proposals"]) + int(row["lifecycle"])) == bool(
            row["binding_sha256"]
        )
        assert bool(
            int(row["settlements"]) + int(row["lifecycle"]) + int(row["components"])
        ) == bool(row["trace_sha256"])
        assert (k in complete) == bool(
            int(row["settlements"]) + int(row["proposals"]) + int(row["lifecycle"])
        )
    assert Counter(r["common"] for r in new.values()) == {
        "complete": 55,
        "component": 1,
        "outside": 283,
    }
    assert sum(bool(r["binding_sha256"]) for r in new.values()) == 46
    assert (
        sum(int(r["proposals"]) > 0 and int(r["settlements"]) > 0 for r in new.values())
        == 6
    )
    assert [
        sum(int(r[f]) for r in new.values())
        for f in ("proposals", "lifecycle", "settlements", "refusals", "components")
    ] == [216, 14, 79, 109, 7]
