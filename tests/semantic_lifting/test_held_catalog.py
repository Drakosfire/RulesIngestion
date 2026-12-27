from collections import Counter
import pytest
from evals.semantic_lifting.srd_effects.composition.held.catalog import paired, table
from semantic_lifting.reviewed import Review, digest


def test_catalog_preserves_identity_scope_and_evidence():
    before = table("common.csv")
    after = table("transfer.csv")
    assert len(after) == 339 and before.keys() == after.keys()
    for k, row in after.items():
        for field in (
            "name",
            "pages",
            "remaining",
            "status",
            "program_sha256",
            "trace_sha256",
        ):
            assert before[k][field] == row[field]
        if row["status"] == "held":
            assert all(
                row[f]
                for f in ("owner", "fact", "full_stop", "entry_stop", "remaining")
            )
            assert int(row["references"]) > 0
        else:
            assert not row["reader"] and not row["full_stop"]
    assert Counter(v["status"] for v in after.values()) == {
        "held": 282,
        "partial": 2,
        "constructed": 55,
    }


def test_component_gains_and_reader_refusals():
    rows = [v for v in table("transfer.csv").values() if v["status"] == "held"]
    assert Counter(r["reader"].split(".")[-1] for r in rows) == {
        "compose": 258,
        "action_links": 24,
    }
    for part, ok, old, new in (
        ("clock", str.isdigit, 192, 200),
        ("capacity", lambda v: v.startswith("["), 2, 11),
    ):
        a, b = [
            {r["spell"] for r in rows if ok(r[part + "_" + suffix])}
            for suffix in ("before", "after")
        ]
        assert len(a) == old and len(b) == new and a < b
    affected = [r for r in rows if r["full_stop"] == "incomplete ownership"]
    assert len(affected) == 31 and all(r["isolated_stop"] for r in affected)
    assert [r["spell"] for r in affected if r["isolated_stop"] == r["full_stop"]] == [
        "spell_darkness"
    ]
    extra = [r for r in rows if r["damage_stop"]]
    assert len(extra) == 6 and all(r["damage_stop"] != r["full_stop"] for r in extra)


def test_refuse_stale_or_divergent_reports(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.write_bytes(b"{}")
    b.write_bytes(b"[]")
    with pytest.raises(Review):
        paired(a, b, digest(b"{}"))
    with pytest.raises(Review):
        paired(a, a, digest(b"[]"))
