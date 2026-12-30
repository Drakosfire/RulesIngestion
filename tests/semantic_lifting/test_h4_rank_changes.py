from copy import deepcopy
import json
from pathlib import Path

import pytest
from semantic_lifting.rank_changes import change_rules
from semantic_lifting.reviewed import Review, canonical, digest
from semantic_lifting.srd_program import Slice


def lower(
    trigger="gain_pilot_level",
    limit=1,
    *,
    number="One",
    when="Gain a level",
    extra=None,
    collection=False,
):
    rule = dict(trigger=trigger, maximum_replacements=limit)
    if collection:
        rule.pop("maximum_replacements")
        rule.update(replacement_source="spellbook", preserves_preparation_count=True)
    rule.update(extra or {})
    mapping = dict(
        subject="pilot", predicate="selection_change", object="swap", summary="table"
    )
    nodes = {
        "root": dict(rank_policy={"changes": True}),
        "swap": dict(mechanics=rule),
        "table": {"class": "Pilot", "number": number, "when": when},
    }
    mapping["witness"] = digest(
        canonical(["pilot", "swap", nodes["swap"], "table", nodes["table"]])
    )
    g = Slice(
        nodes,
        [
            mapping,
            dict(subject="table", predicate="uses_concept", object="pilot"),
            dict(subject="swap", predicate="uses_concept", object="spellbook"),
        ],
        {},
    )
    choices = {"sources": {"pilot": {"requires_collection": collection}}}
    snapshot = deepcopy(g)
    answer = change_rules(g, "root", choices, nodes.__getitem__)
    assert g == snapshot
    return answer["pilot"]


def test_change_scoped_to_local_source():
    assert lower() == {"event": "advance", "limit": "one"}
    for collection in [False, True]:
        assert lower(
            "finish_long_rest",
            "any",
            number="Any",
            when="Finish a Long Rest",
            collection=collection,
        ) == {"event": "refresh", "limit": "all"}


@pytest.mark.parametrize(
    "case",
    [
        dict(number="Any"),
        dict(when="Finish a Long Rest"),
        dict(limit=True),
        dict(limit=2),
        dict(trigger="gain_other_level"),
        dict(extra={"event": "gain_pilot_level"}),
        dict(extra={"requires_other_spell": True}),
        dict(extra={"requires_eligible_pilot_spell": False}),
        dict(extra={"spell_class": "other"}),
        dict(extra={"count": 1}),
        dict(collection=True),
    ],
)
def test_changes_hold_on_unknown_or_disagreement(case):
    with pytest.raises(Review):
        lower(**case)


def test_registered_transfer():
    path = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_changes"
    )
    proof = json.loads((path / "summary.json").read_bytes())
    plan = json.loads((path / "plan.json").read_bytes())
    assert proof["previous"] == plan["freeze"]["gold"]
    assert proof["stats"] == dict(
        controls=2,
        transfer=6,
        sources=8,
        ranks=160,
        rests=160,
        advances=152,
        rejected=5,
        actions=174,
        options=54240,
    )
