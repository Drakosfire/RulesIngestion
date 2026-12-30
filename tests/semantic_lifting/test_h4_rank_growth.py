import json
from pathlib import Path
import pytest
from semantic_lifting.rank_growth import source_values
from semantic_lifting.reviewed import Review
from evals.semantic_lifting.srd_effects.composition.foundations.rank_growth.oracle import (
    cases,
)


def values(detail, rows=None):
    name = "Harrier"
    key = "opaque-source"
    heading = "Hit Point Die"
    records = {
        key: dict(definition_witness=dict(title=name)),
        "traits": dict(
            rows=rows if rows is not None else [[heading, "D14 per Harrier level"]]
        ),
        "entry": dict(mechanics=detail),
    }
    answer, _ = source_values(
        records.__getitem__,
        key,
        "traits",
        "entry",
        heading,
        ({name: 14}, {name: 9}, {}),
    )
    return answer


@pytest.mark.parametrize(
    "detail",
    [
        dict(hit_point_die="D14"),
        dict(trait_grants=["Hit Point Die"], trait_source="traits"),
        dict(core_traits=["Hit Point Die"]),
    ],
)
def test_new_source(detail):
    assert values(detail) == dict(faces=14, initial=14, fixed=9)


@pytest.mark.parametrize(
    "detail",
    [
        {},
        dict(hit_point_die="D12"),
        dict(hit_point_die="D14", core_traits=["Other"]),
        dict(trait_grants=["Hit Point Die"], trait_source="foreign"),
        dict(core_traits="Hit Point Die"),
    ],
)
def test_bad_entry(detail):
    with pytest.raises(Review):
        values(detail)


def test_missing_or_duplicate_traits():
    for rows in [
        [],
        [["Hit Point Die", "D14 per Harrier level"]] * 2,
        [["Hit Point Die", "D14 per Scout level"]],
    ]:
        with pytest.raises(Review):
            values(dict(hit_point_die="D14"), rows)


def test_printed_controls():
    domain = list(cases(dict(fighter=(10, 6), wizard=(6, 4))))
    paired = [
        v
        for kind, rows, _, v in domain
        if kind == "paired" and rows[0][1] == rows[1][1] == 1
    ]
    assert paired == [dict(pools={"10": 1, "6": 1}, base=x) for x in (18, 16)]
    assert sum("hold" in r for _, _, _, r in domain) == 3


def test_full_source_proof():
    here = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_growth"
    )
    summary = json.loads((here / "summary.json").read_bytes())
    assert (
        summary["previous"]
        == json.loads((here / "plan.json").read_bytes())["freeze"]["gold"]
    )
    assert summary["stats"] == dict(
        controls=2,
        transfer=10,
        tracks=12,
        single=240,
        paired=25080,
        scores=360,
        rolls=3060,
        holds=12,
        prior=1,
        actions=174,
        refused=8,
    )
