"""Validate the published consumer projection against the reviewed definition."""
from pathlib import Path
import json
import pytest

from mechanical_definitions import read, unique
from mechanical_definitions.test_fey import PIN


def check(profile):
    definition = read(Path(__file__).with_name('fey.json').read_bytes(), expected_digest=PIN)
    assert profile['schema'] == 'sheet-binding.v1'
    assert profile['definition'] == PIN
    assert profile['book'] == definition.book
    assert profile['page'] == definition.printed_page
    assert profile['ability'] == definition.link.origin
    assert profile['row']['name'].lower().replace(' ', '_') == definition.link.origin
    assert profile['row']['reference'] == 'PHB-2024 326'
    assert profile['choice'] == definition.choice
    assert profile['variants'] == list(definition.variants)
    supported = profile['supported']
    key = supported['key']
    assert key not in profile['numbers']
    assert set(profile['numbers']) | {key} == set(definition.inputs)
    for name, selector in profile['numbers'].items():
        spec = definition.inputs[name]
        assert selector['minimum'] == spec.minimum
        assert selector['maximum'] == spec.maximum
        assert selector['scope'] in ('page', 'document')
        assert selector['field']
    assert supported['requires'] and supported['context']
    assert supported == dict(key='slot', value=3, context='Warlock', requires={
        'spellHeader3': '=== 3rd LEVEL ===', 'spellSlotHeader3': '2 Pact OO'})
    assert type(supported['value']) is int
    assert definition.inputs[key].minimum <= supported['value'] <= definition.inputs[key].maximum


def test_profile():
    profile = json.loads(Path(__file__).with_name('fey.binding.json').read_bytes(),
                         object_pairs_hook=unique)
    check(profile)
    for drift in (dict(variants=[]), dict(definition='0'*64), dict(numbers={}),
                  dict(supported=dict(profile['supported'], value=4))):
        with pytest.raises(AssertionError):
            check({**profile, **drift})
