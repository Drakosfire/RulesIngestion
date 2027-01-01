from copy import deepcopy
import pytest
from semantic_lifting.reviewed import Review
from evals.semantic_lifting.srd_effects.composition.foundations.strike_components.overlay import (
    native_terms,
)


def test_use_existing_hit_and_distance_without_overriding_them():
    entry = {"mode": "ranged"}
    m = dict(
        range_ft=[20, 90],
        hit=dict(
            damage=[
                dict(type="Mist", fixed=2, dice=None),
                dict(type="Frost", fixed=6, dice="1d8 + 2"),
            ]
        ),
    )
    node = dict(mechanics=m)
    result = native_terms(node, entry)
    assert result == dict(
        mode="ranged",
        distances=dict(ranged=[20, 90]),
        damage=[
            dict(type="Mist", amount=2, dice=None),
            dict(type="Frost", amount=6, dice="1d8+2"),
        ],
    )
    for conflict in (
        dict(distances=dict(ranged=[20, 60])),
        dict(damage=[]),
        dict(mode="melee"),
    ):
        with pytest.raises(Review):
            native_terms(node, dict(entry, **conflict))
    for extra in (
        dict(damage=[]),
        dict(conditional=True),
        dict(hit=dict(m["hit"], save=True)),
    ):
        with pytest.raises(Review):
            native_terms(dict(mechanics=dict(m, **extra)), entry)


def test_both_clauses_require_independent_source_agreement():
    pytest.importorskip(
        "gate", reason="offline comparison needs the shared research gate"
    )
    from evals.semantic_lifting.srd_effects.composition.foundations.strike_components.study import (
        agrees,
    )

    text = "Melee Attack Roll: +3, reach 5 ft. Hit: 2 Mist damage plus 6 (1d8 + 2) Frost damage."
    profile = dict(
        bonus=3,
        distances=dict(melee=[5]),
        damage=dict(
            components=[
                dict(kind="Mist", fixed=2),
                dict(kind="Frost", average=6, dice=1, sides=8, modifier=2),
            ]
        ),
    )
    assert agrees(text, "melee", profile)
    for old, new in [
        ("5 ft", "10 ft"),
        ("2 Mist", "1 Mist"),
        ("Frost", "Water"),
        ("1d8", "2d4"),
        ("+ 2", "+ 1"),
        ("6 (", "7 ("),
    ]:
        assert not agrees(text.replace(old, new), "melee", profile)
    changed = deepcopy(profile)
    changed["damage"]["components"].reverse()
    assert not agrees(text, "melee", changed)
    assert not agrees(text + " At dusk only.", "melee", profile)


def test_only_two_part_catalog_notes_change():
    from evals.semantic_lifting.srd_effects.composition.reconcile import catalog

    saved = catalog.read(catalog.CATALOG, "id")
    from tests.semantic_lifting.attack_history import before_sequences
    before = before_sequences(deepcopy(saved))
    count = 0
    for row in before.values():
        basis, mark, _ = row["related_capability"].partition(" | typed hit / ")
        if mark:
            assert " two_parts / " in basis
            assert row["status"] == "unassessed" and not row["joint_program_sha256"]
            row["related_capability"] = basis
            count += 1
    assert count == 96
    assert catalog.strike_components(before) == saved
    with pytest.raises(ValueError, match="component hit baseline"):
        catalog.strike_components(before)


def test_worker_replay_is_scoped_to_the_original_typed_profiles():
    from evals.semantic_lifting.srd_effects.composition.reconcile import catalog

    saved = catalog.read(catalog.CATALOG, "id")
    from tests.semantic_lifting.attack_history import before_sequences
    before = before_sequences(deepcopy(saved))
    owners = []
    for row in before.values():
        basis, mark, _ = row["related_capability"].partition(" | isolated typed replay")
        if mark:
            assert " | typed hit / compiled " in basis
            owners.append(row["component_owner"])
            row["related_capability"] = basis
    assert len(owners) == 96 and len(set(owners)) == 92
    assert catalog.component_worker(before) == saved
    with pytest.raises(ValueError, match="typed worker baseline"):
        catalog.component_worker(before)


def test_only_verified_typed_profiles_receive_service_evidence():
    from evals.semantic_lifting.srd_effects.composition.reconcile import catalog

    saved = catalog.read(catalog.CATALOG, "id")
    from tests.semantic_lifting.attack_history import before_sequences
    before = before_sequences(deepcopy(saved))
    owners = []
    for row in before.values():
        info = row["related_capability"]
        if " | Combat service hit, debit and Undo" in info:
            owners.append(row["component_owner"])
            assert row["status"] == "unassessed" and not row["joint_program_sha256"]
            if " | isolated typed replay" in info:
                row["related_capability"] = info.partition(" | verified starting values")[0]
    assert len(owners) == 265 and len(set(owners)) == 234
    assert catalog.component_service(before) == saved
    with pytest.raises(ValueError, match="typed host baseline"):
        catalog.component_service(before)
