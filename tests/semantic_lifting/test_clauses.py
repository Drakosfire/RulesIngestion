from dataclasses import replace

import pytest

from semantic_lifting.clauses import compare, propose, unit_from_lines


def test_new_terms_and_grounding():
    unit = unit_from_lines(["Veil", "Duration: Focus, up to 3 days"], 2, "a"*64, "demo")
    claim, = propose(1, unit)
    assert claim.key() == (1, "Veil", "requires", "Focus", "creator", "up to 3 days")
    assert claim.candidate(unit).evidence_unit_ids == (unit.unit_id,)
    with pytest.raises(ValueError, match="drift"):
        replace(claim, role="holder").candidate(unit)
    assert compare([claim, claim], [list(claim.key())])["extra"] == [claim.key()]


def test_negation_and_unqualified_text_are_not_support():
    unit = unit_from_lines(["Dazed [Condition]", "Your Focus is not broken."], 0, "b"*64, "demo")
    assert not propose(1, unit)
    other = unit_from_lines(["Aside", "Your Focus is broken."], 0, "c"*64, "demo")
    assert not propose(2, other)


def test_independent_entries_and_missing_qualification():
    a = unit_from_lines(["Vigil", "Your Vigil ends if you have the Numb condition or you die."],
                        0, "a"*64, "demo")
    b = unit_from_lines(["Numb [Condition]", "Your Vigil is broken."], 1, "b"*64, "demo")
    left, = propose(7, a)
    right, = propose(8, b)
    assert left.key()[1:] == right.key()[1:] == ("Numb", "breaks", "Vigil", "holder", "")
    assert left.unit_id != right.unit_id
    text = ("A creature must succeed on a Mind saving throw or have the Numb condition "
            "until the end of its next turn, at which point it must repeat the save.")
    assert not propose(9, unit_from_lines(["Mist", text], 0, "c"*64, "demo"))
    spell = unit_from_lines(["Mist", text + " Some automatically succeed on saves against this spell."],
                            0, "c"*64, "demo")
    edge, = propose(9, spell)
    assert edge.key()[1:5] == ("Mist", "failed-save", "Numb", "target")
