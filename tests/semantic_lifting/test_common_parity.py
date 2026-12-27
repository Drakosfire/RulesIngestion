from scripts.common_parity import request, receipt
from semantic_lifting.reviewed import Review
import pytest


def test_transfer_keeps_critical_input_and_supplied_save_total():
    q = dict(
        face=20,
        hit=[3, 1],
        distance=5,
        target="x",
        neighbors=[dict(id="y", distance=2)],
        saves={"x": {"total": 12}},
    )
    actual = request(q)
    assert actual["strikes"][0]["damage"] == q["hit"]
    assert actual["selected"][0]["roll"] == {"total": 12}
    assert actual["selected"][1]["roll"] is None
    assert "face" in q


def test_pins_cannot_be_erased_before_checking():
    with pytest.raises(Review):
        receipt(dict(result=dict(program="untrusted")), {}, {}, None)
    with pytest.raises(Review):
        receipt(dict(payment=dict(context="other")), {}, {}, "active")
