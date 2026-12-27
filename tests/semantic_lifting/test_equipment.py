import pytest
from semantic_lifting.equipment import specification
from semantic_lifting.reviewed import Review


def sample(properties):
    return specification(
        dict(
            category="Simple Melee Weapons",
            damage="1d6 Piercing",
            properties=properties,
            mastery="Example",
        )
    )


def test_independent_modes():
    row = sample("Thrown (Range 10/30), Versatile (1d8)")
    assert (
        row["range"] == 10
        and row["alternate"]["sides"] == 8
        and row["delivery"] == "Melee"
    )


@pytest.mark.parametrize(
    "bad",
    [
        "Thrown (Range 50/20)",
        "Loading",
        "Partial",
        "Light, Light",
        "Versatile (missing)",
    ],
)
def test_holds(bad):
    with pytest.raises(Review):
        sample(bad)
