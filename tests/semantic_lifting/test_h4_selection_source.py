import pytest
from evals.semantic_lifting.srd_effects.composition.foundations.rank_selections.anchors import (
    anchored,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_selections.source import (
    listings,
)
from semantic_lifting.reviewed import Review, digest


@pytest.mark.parametrize(
    ("saved", "printed"),
    [
        ("blue\nwater", "blue water"),
        ("jet — a bird's flight", "jet a bird’s flight"),
        ("two words", "two words"),
    ],
)
def test_only_exact_contiguous_text(saved, printed):
    units = [dict(text="A — header"), dict(text=saved)]
    expected = digest(("A header " + printed).encode())
    assert anchored(units, expected) == (0, 2, digest(("A header " + saved).encode()))
    with pytest.raises(Review):
        anchored(units * 2, expected)
    with pytest.raises(Review):
        anchored([units[0], dict(text="other"), units[1]], expected)
    with pytest.raises(Review):
        anchored(units, digest(("A header " + printed + "…").encode()))


def test_printed_list_rejects_duplicate_and_incomplete_populations():
    head = (36, 63, 40, "GillSans-SemiBold", 10.5, "Level 2 Other Spells")
    row = (36, 67, 65, "GillSans-Italic", 9.5, "Gale")
    school = (36, 189, 66, "GillSans", 9.5, "Test")
    with pytest.raises(Review, match="duplicate"):
        listings([head, row, row, school])
    with pytest.raises(Review, match="population"):
        listings([head, row, school])
    with pytest.raises(Review, match="ambiguous"):
        listings([row, school])
