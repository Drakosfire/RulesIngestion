# Place a local award on the character timeline

[Goal](plan.json) · [Evaluator](https://github.com/Drakosfire/RulesEngine/pull/128) · [Replay](summary.json) · [Catalog](../../../catalog.csv)

Two level-20 characters can have the same final classes and different
feat options. Fighter 18, Wizard 1, Fighter 1 has Spellcasting when the
Fighter reaches local rank 19. Fighter 19 followed by Wizard 1 lacks
that prerequisite at the earlier choice. The same Boon of Spell Recall
proposal passed in the first sequence and failed in the second.
A second control took Wizard 15 followed by Fighter 4. A general feat
opportunity at Fighter 4 occurs at character level 19, so the level
threshold can already be met without the Fighter 19 heading.

## Reuse

The [existing elections](../rank_feat_worker/README.md) already bind
category, variants, alternative choices, prerequisite anchors, levels
and repeat rules. The [acquisition comparison](../rank_acquisition/README.md)
verifies one reported order against the final ranks. Branch schedules
supply occurrences on the local clock. Each local rank becomes an
index into the total levels earned by its track. Resolve each choice
and observation at that total level. Track and anchor together identify
a prerequisite. Its first occurrence must already have happened.
Prior selections follow the character across all tracks.

In an elective_choices request, owner is the initial track and level
is the total. A mixed request supplies path with ranks, order and
branches. Keep branch absent on that request. Origin awards retain
rank zero. For an award, id carries its source and the total level
where the choice occurred. A score observed for class entry cannot
also establish a score at a different choice. The comparison does
not grant entry permission, an increase or the effect of a feat.

## Measured boundary

Use the single-class fixture's independent award tables as the oracle.
The same compiler, bundle and Buddy adapter served both orders and
then the other ten classes. All 25,080 ordered two-class splits
through total level 20 ran in contiguous blocks. They account for
86,592 choice windows. The additional controls add 35, including
interleaving, return and alternative choices. At each window compare
the whole eligible set. The exhaustive split pass follows one
selection sequence, preferring a new style or repeatable increase.
The targeted controls also try each offered candidate. Background
and origin cases complete the 72 represented award occurrences.
Seventeen candidate identities were offered. Ten malformed or
ineligible requests were refused. A missing dependent branch stopped
the sequence at the affected award. The previous 240 cases and 669
windows reproduced the earlier trace, including 5,032 proposals.
The non-SRD test checks equal anchor labels on distinct tracks.

The two seeds matched. Sixty qualification rows gain evidence. The
four exceptional sources remain held. No definition became fully
executable by this step. The comparison assumes the given choices
without replacements. Other interleavings, incremental scores,
training awards, HP gains and benefits across tracks remain open.
Do not treat a valid prefix as proof of a legal whole character.

## Reproduce

Follow [acquisition setup](../rank_acquisition/README.md#reproduce)
with DungeonOverMind 2f2f0b54 and RulesEngine 33992e7. Keep the
earlier host pins including FTHOST and point MXHOST at Buddy
65c43f3aebac. Keep raw inputs and the run outputs local.

```bash
export MXI="$OUT/acquisition-508.csv"
git show 5cbac50:evals/semantic_lifting/srd_effects/catalog.csv > "$MXI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_mixed_awards
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_mixed_awards.study "$OUT/mixed$seed" || exit 1
  cmp "$OUT/mixed$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/mixed17/observed.json" "$OUT/mixed93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 6eebe09f752080ea98baf60b and 9f9e90b0721a911dadb5757a.
The Rust controls passed 143 tests. The rank and catalog suite
passed 175. Earlier action bodies matched all 174 baselines.
