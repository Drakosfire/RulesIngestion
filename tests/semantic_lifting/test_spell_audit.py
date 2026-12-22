"""Public audit invariants. Native archive required only for full replay."""

import collections
import re

import pytest

from scripts.spell_audit import DATA, portfolio, read_review, validate


def test_ledger():
    families = [
        r.split("|", 3) for r in (DATA / "families.txt").read_text().splitlines()
    ]
    keys = {row[0] for row in families}
    assert len(keys) == len(families) == 25
    for _, name, op, pattern in families:
        assert name and op and not re.search(pattern, "")
    ledger = read_review((DATA / "review.txt").read_text().splitlines(), keys)
    assert len(ledger) == 339
    assert all("Q" not in r[0] for r in ledger.values())
    assert ledger["Wish"][2] and not ledger["Inflict Wounds"][2]
    assert "S" not in ledger["Bless"][0]
    assert "S" in ledger["Faithful Hound"][0]


@pytest.mark.parametrize(
    "bad", ["Bolt DD repeated", "Bolt J unknown", "Bolt D repeat name", "broken row"]
)
def test_bad_review(bad):
    with pytest.raises(ValueError):
        read_review(["Bolt D base", bad], {"D"})


def test_wrong_level_or_missing_identity():
    levels = [
        i
        for i, n in enumerate([27, 57, 57, 42, 34, 38, 31, 20, 17, 16])
        for _ in range(n)
    ]
    spells = {i: {"level": v, "name": str(i)} for i, v in enumerate(levels)}
    names = {str(i): 1 for i in spells}
    validate(spells, names)
    spells[0]["level"] = 1
    with pytest.raises(ValueError):
        validate(spells, names)
    spells[0]["level"] = 0
    del spells[0]
    with pytest.raises(ValueError):
        validate(spells, names)


def test_incremental_counts_are_disjoint_but_order_sensitive():
    req = {"bolt": {"A", "D"}, "burst": {"S", "D"}, "risk": {"D"}, "check": {"S"}}
    for order in ("SAD", "DAS"):
        rows = list(portfolio(req, {"risk"}, order))
        assert sum(r["added"] for r in rows) == rows[-1]["cumulative"] == 3
        assert sum(r["added_if_adjudicated"] for r in rows) == 4
        assert collections.Counter(
            s for r in rows for s in r["cohort"].split()
        ) == collections.Counter(["bolt", "burst", "check"])
        damage = next(r for r in rows if r["code"] == "D")
        assert damage["reach"] == 3 and damage["sole"] == 0
        assert damage["added"] == (2 if order == "SAD" else 0)
