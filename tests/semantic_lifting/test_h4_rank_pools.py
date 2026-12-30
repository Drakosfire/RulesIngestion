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


def test_mixed_domains_and_separate_ownership():
    from collections import Counter
    from evals.semantic_lifting.srd_effects.composition.foundations.rank_pools.oracle import (
        cases,
        inspect,
    )

    keys = [str(i) for i in range(12)]
    counts = Counter()
    for name, rows in cases(keys):
        counts[name] += 1
        assert sum(n for _, n in rows) <= 20 and len(dict(rows)) == len(rows)
    assert counts == dict(singles=240, pairs=25080, mixed=28449)
    profile = dict(
        tracks={k: dict(rows=[dict(x="1", y="2")] * 3) for k in "abc"},
        pools=dict(
            minimum=2,
            sources={k: dict(divisor=3, fields=["x"]) for k in "ab"},
            independent={"c": dict(count="x", tier="y")},
            schedule=[[1], [2], [4]],
        ),
    )
    first = inspect(profile, [("a", 1), ("c", 2), ("b", 1)])
    assert first == dict(
        shared=dict(owners=["a", "b"], held=True), independent={"c": [2, 1]}
    )
    assert inspect(profile, [("a", 2), ("b", 2)])["shared"]["counts"] == [2]
    assert inspect(profile, [("a", 3), ("c", 2)])["shared"] == dict(
        owners=["a"], rank=3, counts=[1]
    )


def test_pool_receipt():
    import json
    from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c

    r = json.loads(
        c.verified(
            c.HERE.parent / "foundations/rank_pools/summary.json",
            "556a75f1e15407fabcafb221dd2ebaf108f37b065257f811a0a13697e4f1cbfa",
        )
    )
    assert r["stats"] == dict(
        singles=240,
        pairs=25080,
        mixed=28449,
        holds=7275,
        separate=19525,
        local=14329,
        combined=28194,
        empty=3971,
        sources=8,
        invalid=51,
        parity=174,
    )
