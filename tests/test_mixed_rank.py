import pytest
from mechanical_definitions.mixed_rank import pools
from semantic_lifting.srd_program import Review


def table():
    return dict(
        slot_columns=list(range(1, 10)),
        columns=["Level"] + [f"Spell Slots Level {i}" for i in range(1, 10)],
        rows=[[str(i), "3", "1"] + ["-"] * 7 for i in range(1, 21)],
    )


def test_printed_capacities():
    data = table()
    assert pools(data)["5"] == {"1": 3, "2": 1}
    data["rows"][4][2] = "-"
    assert pools(data)["5"] == {"1": 3}


@pytest.mark.parametrize("case", ["gap", "duplicate", "column", "missing", "negative"])
def test_bad_progression(case):
    data = table()
    if case == "gap":
        data["rows"][0][-1] = "2"
    if case == "column":
        data["columns"][3] = "Other"
    if case == "missing":
        data["rows"].pop()
    if case == "duplicate":
        data["rows"][1][0] = "1"
    if case == "negative":
        data["rows"][2][2] = "-1"
    with pytest.raises(Review):
        pools(data)
