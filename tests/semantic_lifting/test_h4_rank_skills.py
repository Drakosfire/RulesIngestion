from pathlib import Path
import json

import pytest

from semantic_lifting.rank_skills import facts
from semantic_lifting.reviewed import digest, canonical, Review
from semantic_lifting.srd_program import Slice


def game():
    policy = dict(
        root="adjust",
        typical="uses",
        unique="cap",
        trained="eligible",
        grant="origin",
        heading="Courses",
        anchors={},
    )
    table = ["Courses", "Pick a station"]
    nodes = dict(
        adjust=dict(mechanics=dict(add_proficiency_if_proficient=True)),
        cap=dict(mechanics=dict(max_additions=1)),
        eligible=dict(mechanics=dict(requires_proficiency_in_skill_used=True)),
        uses={},
        origin={},
        cadet={},
        station=dict(rows=[table]),
        boost={},
        vessel=dict(skills=["Scan"]),
        sensors=dict(label="Scan"),
        flight=dict(label="Pilot"),
    )
    g = Slice(nodes, [], {"page": {}})

    def link(k, p, v, **extra):
        g.edges.append(dict(subject=k, predicate=p, object=v, **extra))

    for k in nodes:
        link(k, "supported_by", "page")
    for k in ["adjust", "cap", "eligible"]:
        link(k, "uses_concept", "training", role="context")
    link("training", "has_rule", "boost")
    for k, a in [("sensors", "insight"), ("flight", "agility")]:
        link("uses", "uses_concept", k, role="lists_skill")
        link(k, "uses_concept", a, role="typical_ability")
    link("cadet", "entry_traits", "station")
    link(
        "station",
        "skill_offer",
        "cadet",
        row=digest(canonical(table)),
        allowed=["Pilot", "Scan"],
        count=1,
    )
    return g, policy, {"cadet"}, dict(axes=["agility", "insight"], domains=["vessel"])


def test_choices_come_from_qualified_rows_and_keep_shared_grants():
    args = game()
    edges, p = facts(*args)
    assert p["choices"]["cadet"] == dict(
        source="station", count=1, allowed=["flight", "sensors"]
    )
    assert p["fixed"] == {"vessel": ["sensors"]}
    assert p["limit"] == 1 and p["skills"]["flight"]["axis"] == "agility"
    assert {e["role"] for e in edges} >= {"choice", "fixed", "dimension"}
    args[0].edges.reverse()
    assert facts(*args) == (edges, p)


@pytest.mark.parametrize(
    "change",
    [
        lambda g: g.edges[-1].update(allowed=["Scan", "Scan"]),
        lambda g: g.edges[-1].update(count=True),
        lambda g: g.edges[-1].update(count=3),
        lambda g: g.edges[-1].update(trigger="late"),
        lambda g: g.edges.append(g.edges[-1]),
        lambda g: g.edges.pop(0),
        lambda g: g.nodes["station"]["rows"][0].append("other"),
        lambda g: g.nodes["vessel"].update(mechanics=dict(skills=["Scan"])),
        lambda g: g.nodes["sensors"].update(label="Pilot"),
        lambda g: g.nodes["cap"]["mechanics"].update(max_additions=2),
        lambda g: g.nodes["vessel"].update(skills=["Missing"]),
        lambda g: g.edges.append(
            dict(
                subject="flight",
                predicate="uses_concept",
                object="insight",
                role="typical_ability",
            )
        ),
    ],
)
def test_unknown_or_ambiguous_training_holds(change):
    args = game()
    change(args[0])
    with pytest.raises(Review):
        facts(*args)


def test_reconciliation_population():
    path = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_skills/summary.json"
    )
    summary = json.loads(path.read_text())
    assert summary["stats"] == dict(
        prior=174,
        axes=18,
        owners=12,
        fixed=4,
        transfers=10,
        invalid=51,
        choices=5032,
        overlaps=1628,
    )
    assert len(summary["tracks"]) == 12
    assert summary["tracks"]["bard"]["choices"] == 816 * 4
    assert summary["tracks"]["rogue"]["choices"] == 210 * 4
