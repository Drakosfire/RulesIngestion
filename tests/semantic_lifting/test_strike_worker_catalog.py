from copy import deepcopy

import pytest

from evals.semantic_lifting.srd_effects.composition.reconcile import catalog


def test_replay_requires_the_frozen_catalog_and_keeps_unassessed_status():
    saved = catalog.read(catalog.CATALOG, "id")
    from tests.semantic_lifting.attack_history import before_sequences
    restored = before_sequences(deepcopy(saved))
    for row in restored.values():
        row["related_capability"] = row["related_capability"].partition(" | typed hit / ")[0]
    suffix = " | isolated strike replay"
    owners = []
    for row in restored.values():
        info = row["related_capability"]
        if suffix in info:
            assert row["status"] == "unassessed" and not row["joint_program_sha256"]
            assert " | owned strike / compiled only " in info
            owners.append(row["component_owner"])
            row["related_capability"] = info.partition(suffix)[0]
        else:
            assert " | owned strike / compiled only " not in info
    assert len(owners) == 169 and len(set(owners)) == 152
    assert catalog.strike_worker(restored) == saved
    with pytest.raises(ValueError, match="strike worker baseline"):
        catalog.strike_worker(restored)
