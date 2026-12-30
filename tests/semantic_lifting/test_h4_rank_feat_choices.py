"""Another configuration, with a prerequisite measured in two unrelated dimensions."""

from pathlib import Path
from copy import deepcopy
import json

import pytest
from semantic_lifting.rank_feat_choices import terms, verify_edges
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice


def crew():
    nodes = dict(
        elective={},
        group=dict(mechanics=dict(category_specific_requires_match=True)),
        limit=dict(mechanics=dict(default_max_instances=1)),
        needs=dict(mechanics=dict(feature_can_waive=True)),
        start=dict(mechanics=dict(count=1, source="background")),
        yard=dict(
            definition_witness=dict(family="background", title="Shipyard"),
            entitlement=dict(feature="rescue", list="void"),
        ),
        rescue=dict(definition_witness=dict(family="feat", title="Rescue")),
        scope=dict(available_lists=["Void", "Orbit"]),
        again=dict(mechanics=dict(requires_different_list=True)),
        sortie=dict(
            minimum_level=3,
            definition_witness=dict(family="feat", title="Sortie"),
            mechanics=dict(
                any_ability=["Lift", "Thrust"],
                minimum_score=5,
                requires_feature="Docking",
            ),
        ),
        crew=dict(definition_witness=dict(family="species", title="Crew")),
        berth={},
        mentor=dict(class_level=2),
    )
    edges = [dict(subject=k, predicate="supported_by", object="station") for k in nodes]
    for k, p, o in [
        ("rescue", "has_rule", "scope"),
        ("rescue", "has_rule", "again"),
        ("berth", "uses_concept", "crew"),
        ("mentor", "feature_evidence_for", "pilot"),
    ]:
        edges.append(dict(subject=k, predicate=p, object=o))
    policy = dict(
        root="elective",
        category_rule="group",
        repeat_rule="limit",
        prerequisite_rule="needs",
        groups={"Initial": ["rescue"], "Trained": ["sortie"]},
        qualified={"rescue": ["again", "scope"]},
        fixed=dict(source="start", category="Initial"),
        lineage=dict(berth="Initial"),
        milestones={"Promotion": dict(category=None)},
        conditional={},
    )
    branches = dict(
        pilot=dict(
            definitions=dict(
                bay=dict(title="Docking", rank=1, refs=[], owner="pilot"),
                award=dict(title="Promotion", rank=2, refs=["mentor"], owner="pilot"),
            ),
            entries=[dict(rank=i, anchors=["award"]) for i in (2, 5)],
        )
    )
    return (
        Slice(nodes, edges, {"station": {}}),
        policy,
        dict(x="Lift", y="Thrust"),
        branches,
    )


def test_crew_electives():
    g, p, axes, branches = crew()
    edges, port, _ = terms(g, p, axes, branches)
    assert port["awards"]["mentor"]["ranks"] == [2, 5]
    assert port["awards"]["yard"]["variant"] == "Void"
    assert port["awards"]["berth"]["owner"] == "crew"
    assert port["options"]["rescue"]["repeat"]
    assert port["options"]["sortie"] == dict(
        label="Sortie",
        category="Trained",
        level=3,
        repeat=False,
        variants=[],
        any_axis=["x", "y"],
        minimum=5,
        features=[["pilot", "bay"]],
    )
    g.edges.extend(deepcopy(edges))
    verify_edges(g, edges)
    g.edges[-1]["terms"]["ranks"] = [2]
    with pytest.raises(Review):
        verify_edges(g, edges)


@pytest.mark.parametrize(
    "fault",
    [
        "missing",
        "duplicate",
        "extra",
        "rank",
        "origin",
        "requirement",
        "dimension",
        "scope",
        "source",
        "lineage",
        "level",
    ],
)
def test_ambiguous_or_incomplete_choice_domains(fault):
    g, p, axes, b = crew()
    if fault == "missing":
        p["groups"].pop("Trained")
    if fault == "duplicate":
        p["groups"]["Initial"].append("sortie")
    if fault == "extra":
        p["milestones"]["Phantom"] = {"category": None}
    if fault == "rank":
        b["pilot"]["entries"].reverse()
    if fault == "origin":
        g.nodes["yard"]["entitlement"]["list"] = "unknown"
    if fault == "requirement":
        b["pilot"]["definitions"].pop("bay")
    if fault == "dimension":
        axes["q"] = "Lift"
    if fault == "scope":
        g.nodes["scope"]["available_lists"].append("Void")
    if fault == "source":
        g.evidence.clear()
    if fault == "lineage":
        p["lineage"]["berth"] = "Other"
    if fault == "level":
        g.nodes["sortie"]["minimum_level"] = True
    with pytest.raises(Review):
        terms(g, p, axes, b)


def test_recorded_population():
    summary = json.loads(
        Path(
            "evals/semantic_lifting/srd_effects/composition/foundations/rank_feat_choices/summary.json"
        ).read_text()
    )
    assert summary["stats"] == dict(
        prior=174,
        definitions=17,
        sources=33,
        occurrences=72,
        categories=4,
        pending=4,
        transfers=19,
        invalid=54,
    )
    assert len(summary["sources"]) == len(set(summary["sources"]))
