from copy import deepcopy
import pytest
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog


def test_catalog_keeps_execution_credit_unchanged():
    saved = catalog.read(catalog.CATALOG, "id")
    from tests.semantic_lifting.attack_history import before_sequences
    restored = before_sequences(deepcopy(saved))
    for row in restored.values():
        row["related_capability"] = row["related_capability"].partition(" | typed hit / ")[0]
    terms = {}
    for k, row in restored.items():
        old, mark, term = row["related_capability"].partition(" | owned strike / ")
        if mark:
            terms[k] = term
            row["related_capability"] = old
            assert row["status"] == "unassessed" and not row["joint_program_sha256"]
    assert len(terms) == 175
    assert sum(term.startswith("compiled only ") for term in terms.values()) == 169
    assert sum(term == "needs form" for term in terms.values()) == 5
    assert sum(term == "needs recharge" for term in terms.values()) == 1
    assert catalog.owned_strikes(restored) == saved
    with pytest.raises(ValueError, match="strike baseline"):
        catalog.owned_strikes(restored)
