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

## Offline qualification

Build the release controls in RulesEngine and add `--score` to the build above.
Keep CARGO_TARGET_DIR and the factory environment available. Run in a fresh
private output directory. The replay compares every interrupted prefix twice,
then checks the complete result digest. No inference or live access.

| Control | Observed result |
| --- | --- |
| Eldritch Blast | Levels 1, 5, 6, 11, 17 gave 1, 2, 2, 3, 4 attacks. A level-six Warlock with +4 and +3 hit AC 16 on a 9. Two fives on a critical plus the selected modifier gave 14. |
| Fire Bolt | Same levels gave 1, 2, 2, 3, 4 d10 on one attack. |
| Scorching Ray | Slots 2 and 3 produced three and four 2d6 attacks. One proposed spend per cast. A resisted hit, critical, miss and repeated hit updated each recipient independently. |
| Between hits | A recipient maintained Bless on the attacker. A 7 plus 7 plus 2 hit AC 16. Five damage became two. A Constitution 9 plus 1 maintained Bless at DC 10. A failed check removed it, making the next 7 miss. Temporary HP absorbed damage without hiding that check. |
| Modifiers | Bless and Bane changed attack totals. Advantage and disadvantage selected the face before natural exceptions. Opposed flags canceled. A natural 1 missed AC 1 and a natural 20 hit AC 40. |

23 proposals and 10 deliberate holds. Missing AC, unexplained printed
damage, uncertain ordering, a repeat at zero HP, unsupported effects,
empty inventory, exhausted turn limit, incorrect class, missing save bonus
and incomplete defenses all withheld the proposal. Ten invalid transcripts
were rejected, including changed AC with a fresh snapshot digest, stale or
reordered replies, duplicate occurrence, malformed dice and extra answers.

The graph release is ce39ad4d2a0b4a10ecabb2c250b58a3cb4103300cc26a497cc7783d311209bb8.
The compiled attack pin is 02ee247612b820b781cd9458525428e4157f4c3809f213d6833b7b0f1b555e6d.
The 33-result digest is a039ae8e6328b0468ef87db1398c8c3fb40c445f62aec2da17f6b04771122377.
All 22 individual edge omissions failed compilation. Prior death, mitigation,
concentration, Sleep (14 original and 14 renamed), Hideous Laughter,
applicability, overlap, multi-target and action factory controls passed.

## What to preserve

* A scaling table needs an explicit quantity. Counting attacks and counting
  dice have different consequences even when the tables look identical.
* The attack procedure orders steps inside a hit. Separate rolls and target
  assignment on SRD pages 127 and 159 do not settle all timing between hits.
  See DungeonOverMind Docs/Plans/RulesGraph/srd-attacks.md. Require an
  adjudicated order, predeclared recipients and fixed external circumstances.
  Recompute internal state after every hit. Never reuse simultaneous damage.
* The synthetic Warlock exercises the printed numbers. A +4 alone cannot
  identify a selected invocation. Require a reviewed grant, feature and
  choice, then let the user opt in per hit. No live sheet was modified.
* This is a separate offline control using the factory session and existing
  resolution code. It takes an authorized occurrence and qualified creature
  roster. It covers Bless and Bane, reviewed situational flags and simple
  defenses. Other effects, reactions, weapons, changing spatial facts,
  post-zero follow-up attacks, live UI and atomic persistence remain outside
  this proof. The host owns authentication and concurrency.
