"""Compile one reviewed layout into inert Combat cards. Never read a player."""
from hashlib import sha256
import json
from pathlib import Path

from mechanical_definitions import preview, read

ROOT = Path(__file__).parent
DEFINITION = '8ade26784334f405f04b7a4a19ba6cbe6d7ba2e39f7030e0b0f897d6369543ab'
PROFILE = 'afdf83400a5ecd31d7f0b90f72e8131bfb5f4f0a50aeac183046d7f20cb66322'


def compile_cards():
    data = (ROOT / 'fey.binding.json').read_bytes()
    if sha256(data).hexdigest() != PROFILE:
        raise ValueError('Profile changed')
    slot = json.loads(data)['supported']['value']
    definition = read((ROOT / 'fey.json').read_bytes(), expected_digest=DEFINITION)
    # Only the level is fixed. Keep direct caster references symbolic.
    c = preview(definition, dict(slot=slot, attack=1, dc=1, proficiency=1,
                                 mood='fuming'))['creature']
    body, blade = c['body'], c['fey_blade']
    damage = blade['damage']
    scores = ' · '.join(f'{key.upper()} {c["scores"][key]} ({c["scores"][key+"_save"]:+})'
                        for key in ('str', 'dex', 'con', 'int', 'wis', 'cha'))
    return dict(
        definition=DEFINITION, profile=PROFILE, fixed=dict(slot=slot),
        title='Summon Fey', kind='Fey Spirit', source='PHB 2024 · p. 326',
        choice='Mood', ac=body['ac'], hp=body['hp'],
        rounds=600, duration='Up to 1 hour · Concentration', concentration=True,
        initiative='after', end_at_hp=definition.link.at_or_below,
        lines=[
            ['Small Fey · Neutral', f"Walk {body['walk_ft']} ft · Fly {body['fly_ft']} ft"],
            ['Scores (saves)', scores],
            ['Traits', 'Immune to Charmed · Darkvision 60 ft · Passive Perception 10'],
            ['Languages', 'Speaks Sylvan and understands the caster’s languages.'],
            ['Proficiency', '{proficiency:+} · No CR · 0 XP'],
            ['Multiattack', f"{c['multiattack']['attacks']} Fey Blade attack"],
            ['Fey Blade', 'Melee {attack:+} · Reach 5 ft · '
             f"{damage['count']}d{damage['sides']}+{damage['bonus']} Force"],
            ['Fey Step · Bonus action', 'Teleport up to 30 ft to a visible empty space, then apply the mood.'],
            ['Orders', 'Allied. Free verbal commands. Without orders, Dodge and move away from danger.'],
        ],
        variants=dict(
            fuming=['Fuming', 'Advantage on the spirit’s next attack roll this turn.'],
            mirthful=['Mirthful', 'One visible creature within 10 ft of the spirit makes a Wisdom save '
                      '(DC {dc}). On failure both summoner and spirit charm it for 1 minute or until damaged.'],
            tricksy=['Tricksy', 'Place a 10 ft cube of magical darkness within 5 ft of the spirit '
                     'until the end of its next turn.']),
        guidance='Choose a visible empty space within 90 ft. Action · V, S, gilded flower worth at least 300 GP.',
    )


if __name__ == '__main__':
    print(json.dumps(compile_cards(), ensure_ascii=False, indent=2))
