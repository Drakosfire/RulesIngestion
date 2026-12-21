from mechanical_definitions.companion_export import compile_cards, DEFINITION, ROOT
from mechanical_definitions import read, preview


def test_disposable_cards():
    cards = compile_cards()
    d = read((ROOT / 'fey.json').read_bytes(), expected_digest=DEFINITION)
    assert list(cards['variants']) == list(d.variants)
    assert cards['initiative'] == 'after' and d.link.turn == 'after_initiator'
    assert cards['concentration'] and d.link.sustain == 'concentration'
    assert cards['rounds'] * 6 == d.link.duration * 3600
    for mood, (_, text) in cards['variants'].items():
        values = dict(slot=3, attack=7, dc=15, proficiency=3, mood=mood)
        creature = preview(d, values)['creature']
        assert cards['hp'] == creature['body']['hp'] == 30
        assert cards['ac'] == creature['body']['ac'] == 15
        assert 'Melee +7 · Reach 5 ft · 2d6+6' in dict(cards['lines'])['Fey Blade'].format(**values)
        assert ('DC 15' in text.format(**values)) == (mood == 'mirthful')
