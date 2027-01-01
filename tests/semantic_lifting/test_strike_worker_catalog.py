from copy import deepcopy

import pytest

from evals.semantic_lifting.srd_effects.composition.reconcile import catalog


def test_replay_requires_the_frozen_catalog_and_keeps_unassessed_status():
    saved = catalog.read(catalog.CATALOG, "id")
    restored = deepcopy(saved)
    suffix = " | isolated strike replay"
    owners = []
    for row in restored.values():
        info = row["related_capability"]
        if info.endswith(suffix):
            assert row["status"] == "unassessed" and not row["joint_program_sha256"]
            assert " | owned strike / compiled only " in info
            owners.append(row["component_owner"])
            row["related_capability"] = info.removesuffix(suffix)
        else:
            assert " | owned strike / compiled only " not in info
    assert len(owners) == 169 and len(set(owners)) == 152
    assert catalog.strike_worker(restored) == saved
    with pytest.raises(ValueError, match="strike worker baseline"):
        catalog.strike_worker(restored)
