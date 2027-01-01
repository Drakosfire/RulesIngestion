# Size-qualified consequences on a hit

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/985) ·
[Earlier screen](../attack_composition/README.md) ·
[Installed roster](../choice_roster/README.md) ·
[Decisions by occurrence](comparison.json) · [Single catalog](../../../catalog.csv)

## Decision

Start with Wolf Bite and Stone Giant Boulder. Compare a target property
against a set on a hit, then grant an independently defined condition
until its own end event. The configured property is creature size.
Keep the condition independent of the attacker and of the amount of
damage taken. Verify timing, condition immunity, later attacks, movement,
standing, zero HP and Undo before granting execution credit. Asking for
the relevant size or distance band is acceptable when the host has no
verified fact. Unknown is not a failed comparison.

The 505 compiled programs matched all 327 installed grants. The 265
single attacks and 164 held attacks exhaust the 429 printed entries.
The same graph supports 62 of 181 sequences. No status changes here.

* Of 37 held attacks mentioning Prone, 18 end with just this rider.
  Fifteen are melee, three ranged. Four thresholds are Medium, ten
  Large and four Huge. Twelve owners still need reviewed starting values.
* 17 have a direct link to the condition. Hill Giant Club has the sizes
  and condition label but lacks the link. Five have prone_sizes, four
  have maximum_target_size, one has sizes. Eight need explicit sizes.
  Retain the existing physical evidence when authoring these fields.
  Compare printed dice and average separately. Earth Elemental's
  fixed_damage alone misses the roll.
* Of the other 19, 17 have movement clauses (including a recharge and
  a form restriction). One has alternative damage while Bloodied.
  Gibbering Mouther adds death and absorption. Matching the size clause
  as a substring would silently omit those effects.
* Six parent actions would have all required strikes if the 18 transfer.
  Water Elemental and Ankylosaurus repeat. Djinni, Earth Elemental and
  Stone Giant permit choices. Brown Bear still requires a fixed mix.
  Recheck the sequence relationships, opportunity state and actual
  replay separately. Four more linked parents lack another strike.

Use the existing path from prone to glossary_prone_effect, the area
grant and standard movement implementations. The graph contains the
size ordering in glossary_size prose. Publish validated ordered facts
and bind them to reviewed evidence before compilation. Avoid parsing
them in Combat. Combat already distinguishes standard posture from
manual flags and zero-HP state. A manual label cannot replace a timed
term. The creature service currently refuses relevant active effects.

## Reproduce

Start from the linked roster environment with DungeonOverMind 26271ea1,
RulesEngine ad2e9a79 and Buddy's serving commit available. Keep the
earlier private physical evidence. CAOUT is the verified choice graph.
CCOUT contains the matching installed release. Use fresh output paths.

```sh
set -e
export CBENGINE=ad2e9a79ecf3bd7156530866b95baccd544d7438
export CCMERGE=a883dc08651786478b1101eb5aaff545a760ccd2
export CDI="$ZZ/before-conditional-hits.csv"
git show d513f1e6:evals/semantic_lifting/srd_effects/catalog.csv > "$CDI"
for seed in 17 93
do
 PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.conditional_hit_evidence.study "$ZZ/conditionalHits$seed"
 for file in comparison.json summary.json
 do
  cmp "$ZZ/conditionalHits$seed/$file" "$F/conditional_hit_evidence/$file"
 done
done
```

The first comparison omitted the earlier quantity assessment. Restoring
it revealed 22 genuine additions. Check all 48 counts today, verify those
22 against the installed programs, then reconstruct the original screen
without the additions. The earlier decisions match exactly. Both source
orders refused 72 mutations covering wrong owner, omitted consequence,
additional rider and altered threshold. Receipts 55cd69218af6deff08b933fe
and 249637bd72ccf6b824b56166. The review file is an offline expectation.
It never grants an action or supplies a runtime rule.
