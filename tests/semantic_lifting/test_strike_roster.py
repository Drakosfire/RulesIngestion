from copy import deepcopy

import pytest

from evals.semantic_lifting.srd_effects.composition.foundations.strike_roster.roster import (
    anchor,
    project,
    verify_value,
)
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog
from semantic_lifting.reviewed import Review, Slice, canonical, digest


def test_labels_tolerate_baseline_shift_but_refuse_competing_or_missing_numbers():
    header = [
        (63, 21, "Optima-Bold", "AC"),
        (78, 22, "Optima-Regular", "12"),
        (166, 21, "Optima-Bold", "Initiative"),
    ]
    assert verify_value(header, "AC", 12) == [78, 22]
    for extra in (header[:1], header[1:2]):
        with pytest.raises(Review, match="ambiguous"):
            verify_value(header + extra, "AC", 12)
    with pytest.raises(Review, match="disagreement"):
        verify_value(header, "AC", 13)
    with pytest.raises(Review, match="ambiguous"):
        verify_value(header[:1], "AC", 12)


def test_duplicate_titles_do_not_identify_an_owner():
    w = dict(page=10, x=63, y=10, title="Same", family="monster", source="volume")
    actor = dict(definition_witness=w, mechanics=dict(ac=11, hp=20))
    action = dict(
        component_witnesses=[dict(w, owner="a", section="Actions", y=95)],
        strike_source="volume",
    )
    g = Slice(
        {"a": actor, "b": dict(definition_witness=dict(w, page=11)), "c": action},
        [],
        {},
    )
    spans = [
        (p, x, y, "Optima-" + font, 10, t)
        for p in (10, 11)
        for x, y, font, t in [
            (63, 42, "Bold", "AC"),
            (75, 42, "Regular", "11"),
            (63, 54, "Bold", "HP"),
            (75, 54, "Regular", "20 (5d6 + 3)"),
        ]
    ]
    reviewed = {f"{p}@63,10": dict(ac=11, hp=20) for p in (10, 11)}
    graph = anchor(g, "volume", spans, reviewed, {"a", "b"})

    def rows(owner):
        program = dict(ports=dict(offer=dict(profile=dict(owner=owner))), held=[])
        return {"c": dict(program=program, sha256=digest(canonical(program)))}

    assert project(graph, rows("a")).keys() == {"a"}
    with pytest.raises(Review, match="unbound"):
        project(graph, rows("b"))
    with pytest.raises(Review, match="duplicate"):
        project(Slice(graph.nodes, graph.edges * 2, {}), rows("a"))
    with pytest.raises(Review, match="identity"):
        anchor(g, "other", spans, reviewed, {"a", "b"})
    actor["mechanics"]["base_ac"] = 12
    with pytest.raises(Review, match="conflicting"):
        anchor(g, "volume", spans, reviewed, {"a", "b"})


def test_starting_facts_add_no_live_credit():
    saved = catalog.read(catalog.CATALOG, "id")
    from tests.semantic_lifting.attack_history import before_sequences
    prior = before_sequences(deepcopy(saved))
    for row in prior.values():
        row["related_capability"] = row["related_capability"].partition(" | typed hit / ")[0]
    owners = []
    for row in prior.values():
        info, mark, _ = row["related_capability"].partition(
            " | verified starting values"
        )
        if mark:
            assert info.endswith(" | isolated strike replay")
            assert row["status"] == "unassessed" and not row["joint_program_sha256"]
            owners.append(row["component_owner"])
            row["related_capability"] = info
    assert len(owners) == 169 and len(set(owners)) == 152
    assert catalog.strike_roster(prior) == saved
    with pytest.raises(ValueError, match="strike roster baseline"):
        catalog.strike_roster(prior)


def test_combat_service_proof_preserves_every_status_and_hold():
    saved = catalog.read(catalog.CATALOG, "id")
    from tests.semantic_lifting.attack_history import before_sequences
    before = before_sequences(deepcopy(saved))
    for row in before.values():
        row["related_capability"] = row["related_capability"].partition(" | typed hit / ")[0]
    count = 0
    for row in before.values():
        basis, mark, _ = row["related_capability"].partition(
            " | Combat service hit, debit and Undo"
        )
        if mark:
            assert basis.endswith(" | verified starting values")
            assert row["status"] == "unassessed"
            row["related_capability"] = basis
            count += 1
    assert count == 169
    assert catalog.strike_host(before) == saved
    with pytest.raises(ValueError, match="strike host baseline"):
        catalog.strike_host(before)
