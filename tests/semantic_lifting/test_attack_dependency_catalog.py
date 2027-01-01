import pytest
from collections import Counter
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog
from tests.semantic_lifting.attack_history import before_sequences


def test_dependency_notes_replay_without_promoting_actions_or_owners():
    saved = catalog.read(catalog.CATALOG, "id")
    before = before_sequences({k: dict(row) for k, row in saved.items()})
    changed = [k for k in saved if saved[k] != before[k]]
    notes = [saved[k]["related_capability"] for k in changed]
    assert len(changed) == 344
    assert sum("sequence screen " in line for line in notes) == 181
    assert sum(" | impact clues / " in line for line in notes) == 164
    assert sum(" / referenced / " in line for line in notes) == 64
    assert Counter(
        "match" if "quantity match" in line else "missing"
        for line in notes
        if " / quantity " in line
    ) == {"match": 26, "missing": 22}
    assert all(saved[k]["status"] == "unassessed" for k in changed)
    paid = [line for line in notes if " / repeated action / " in line]
    assert len(paid) == 48
    assert all(" / repeat / referenced / " in line and line.endswith("service debit and Undo") for line in paid)
    choices = [line for line in notes if " / free choice / " in line]
    assert len(choices) == 14
    assert all(" / choice / referenced / " in line and line.endswith("service debit and Undo") for line in choices)
    qualified = [line for line in notes if " | conditional hit / " in line]
    assert len(qualified)==18
    assert all(line.endswith("service debit and Undo") for line in qualified)
    assert Counter(line.split("Prone through ")[1].split(" / ")[0] for line in qualified)=={
        "Medium":4, "Large":10, "Huge":4}
    assert sum(" | impact clues / " in line and line not in qualified for line in notes)==146
    holds = [line for line in notes if "sequence screen " in line and line.endswith(" / held")]
    promoted = [n for n in notes if " / conditional sequence / " in n]
    assert len(promoted) == 5
    assert sum(" / transfer / " in n for n in promoted) == 3
    assert sum(" / choice / " in n for n in promoted) == 3
    assert all(n.endswith("service debit and Undo") for n in promoted)
    assert len(holds) == 114
    assert sum(" / referenced / " in line for line in holds) == 2
    assert catalog.attack_dependencies(before) == saved
    with pytest.raises(ValueError, match="attack dependency baseline"):
        catalog.attack_dependencies(before)
