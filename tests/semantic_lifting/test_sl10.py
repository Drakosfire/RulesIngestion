from scripts.sl10_score import covers, totals, native_view
from types import SimpleNamespace


def test_joint_support_and_complete_alternatives():
    groups = [{"a", "b"}, {"c", "d"}]
    assert not covers(groups, {"a", "c"})
    assert not covers([set()], set())
    assert covers(groups, {"b", "a"})


def test_missing_reference_lookup_does_not_create_support():
    from scripts.sl10_score import candidate_records
    from collections import defaultdict

    table = defaultdict(set, {"present": {"r"}})
    for _ in range(2):
        assert candidate_records([{"missing"}], table) == {"missing": []}
        assert not covers([{"missing"}], table.keys())


def test_held_cells_remain_outside_verified_rows():
    r = SimpleNamespace(
        index={"tables": {"table": {"entries": [], "held_entries": [{}]}}}
    )
    assert native_view(r) == ({}, {})


def test_delivery_and_access_are_separate():
    def row(h, l, b):
        return {"flags": dict(H=h, L=l, gold=l, auto=h, bound=b, with_rows=True)}

    result = totals(
        {
            "one": [row(False, True, False), row(True, False, True)],
            "two": [row(True, True, True)],
        }
    )
    assert result["arms"]["H"] == [2, 1]
    assert result["changes"]["H"] == dict(gains=1, losses=1)
    assert result["available_losses"] == 1 and result["bound_losses"] == 0
