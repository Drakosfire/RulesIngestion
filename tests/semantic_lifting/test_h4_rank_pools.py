import pytest
from evals.semantic_lifting.srd_effects.composition.foundations.rank_pools.example import (
    verify,
)
from semantic_lifting.reviewed import Review, digest


@pytest.mark.parametrize(
    ("text", "offset", "before", "after", "original"),
    [("open", 2, "", "- ", "op- en"), ("it's", 2, "'", "’", "it’s")],
)
def test_verified_typography(text, offset, before, after, original):
    row = dict(
        unit_text=before,
        printed=after,
        offset=offset,
        locator=digest(original.encode()),
    )
    verify(row, text)
    for wrong in (
        dict(row, offset=offset + 1),
        dict(row, printed="a"),
        dict(row, locator=digest(text.encode())),
    ):
        with pytest.raises(Review):
            verify(wrong, text)
