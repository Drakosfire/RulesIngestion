# H4 attack resolution

Goal — use the existing action interaction, roll and damage controls to resolve
one or more independent attacks from typed graph relationships and a reviewed
Combat occurrence. Prove transfer across Eldritch Blast, Fire Bolt and
Scorching Ray, including split and repeated recipients, misses, criticals,
concentration loss between hits, holds and retry. Offline only.

Build with the action factory environment and native archives using
`python -m scripts.attacks_build "$A" "$Z" --out "$fresh"`.
Use the registered DungeonOverMind attack protocol and the same pinned
parents as the factory. Graph revision 12 adds the attack relationships.
Remove each new edge separately and require failure. The spell names live
in the controls. The compiler consumes roles, price, scaling axis and hit
rules. See DungeonOverMind #256 and #257 and DungeonMindBuddy #8488.
