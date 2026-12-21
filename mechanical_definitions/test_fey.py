import os
from pathlib import Path

import pytest

from mechanical_definitions import preview, read, verify_source

PIN = '8ade26784334f405f04b7a4a19ba6cbe6d7ba2e39f7030e0b0f897d6369543ab'
CAST = dict(slot=3, attack=7, dc=15, proficiency=3, mood='mirthful')


@pytest.fixture
def definition():
    return read(Path(__file__).with_name('fey.json').read_bytes(), expected_digest=PIN)


def test_source(definition):
    if 'LOCAL_PHB' not in os.environ:
        pytest.skip('requires private PDF')
    path = Path(os.environ['LOCAL_PHB'])
    verify_source(definition, path)
    definition.regions['blade'].pixels = '0' * 64
    with pytest.raises(ValueError, match='region mismatch: blade'):
        verify_source(definition, path)


@pytest.mark.parametrize('slot', range(3, 10))
@pytest.mark.parametrize('mood', ['fuming', 'mirthful', 'tricksy'])
def test_cast(definition, slot, mood):
    inputs = dict(CAST, slot=slot, mood=mood)
    result = preview(definition, inputs)
    assert result == preview(definition, inputs)
    assert result['ability']['cast']['min_gp'] == 300
    assert result['link'] == dict(
        cite='bond', origin='summon_fey', companion='fey_spirit', count=1,
        controller='initiator', initiative='shared', turn='after_initiator',
        duration=1, unit='hour', sustain='concentration', end_stat='hp',
        at_or_below=0, ends_with_origin=True)
    creature = result['creature']
    assert creature['body'] == dict(ac=12+slot, hp=30+10*(slot-3), walk_ft=30, fly_ft=30)
    assert creature['traits']['proficiency'] == 3
    assert creature['multiattack']['attacks'] == slot//2
    assert creature['fey_blade'] == dict(
        roll='melee', attack=7, reach_ft=5, damage_type='force',
        damage=dict(count=2, sides=6, bonus=3+slot))
    assert creature['fey_step']['teleport_max_ft'] == 30
    expected = {
        'fuming': dict(roll='spirit_next_attack', grant='advantage', until='current_turn_end'),
        'mirthful': dict(targets=1, target='visible_creature', from_spirit_ft=10,
                         save='wisdom', dc=15, failure='charmed', by='caster_and_spirit',
                         minutes=1, early_end='target_takes_damage'),
        'tricksy': dict(area='magical_darkness', cube_ft=10, from_spirit_ft=5,
                        until='spirit_next_turn_end'),
    }
    assert result['variant'] == {mood: expected[mood]}


def test_other_inputs(definition):
    result = preview(definition, dict(CAST, attack=9, dc=17, proficiency=4))
    assert result['creature']['fey_blade']['attack'] == 9
    assert result['creature']['traits']['proficiency'] == 4
    assert result['variant']['mirthful']['dc'] == 17


@pytest.mark.parametrize('change', [
    dict(slot=2), dict(slot=10), dict(slot=True), dict(mood='other'),
    dict(dc='15'), dict(attack=None), dict(extra=5), dict(proficiency=0)])
def test_bad_inputs(definition, change):
    with pytest.raises(ValueError):
        preview(definition, {**CAST, **change})
    with pytest.raises(ValueError):
        preview(definition, {'slot': 3})
