# Equipment training from classes and recorded choices

[Registered comparison](https://github.com/Drakosfire/DungeonOverMind/pull/815)
using the [earned options](../rank_alternative_change_worker/README.md),
[class entry](../rank_joining_training/README.md) and
[weapon properties](../equipment_host/README.md).

A class grants different things on first and later entry. Record an
explicit scope even when no training is granted. A joining Rogue has
no armor_training field. The core_traits reference to Armor Training
delegates to the original column and yields all three light armors.
A joining Fighter does not receive the initial heavy armor grant.
A Monk's Martial filter admits three weapons with Light. A Rogue's
admits five with Finesse or Light, including two with both, once each.
The property of a Light Crossbow cannot be inferred from its name.

Use the original training_initial and entry_source references.
The reviewed configuration maps distinct column values to category
and property restrictions. Keep these SRD vocabulary mappings in
the graph. Lower membership to item identities independently for
each source, including conditional grants selected through the
existing menu. Changing a choice can remove just one contributor.
The first attempt used the training_ prefix, which the saving throw
reader correctly rejected as unexpected evidence. Give these three
relationships their own exact predicates. Earlier validators and
their evidence remain intact.

## Results and boundaries

First bind Fighter, Cleric and Protector. Freeze the compiler and
admit the other ten classes and Warden through the same graph
rules. Compare to the printed core tables and joining paragraphs
on pp. 26–81 and the two item tables on pp. 91–92. All 1,326
coordinates matched, 541 positive and 785 negative. This is 51
items times 12 starting, 12 joining and two selected grants.
It counts training from each source in isolation. No new items
have become executable. The 80 links each failed deletion and
redirection checks. All 174 action programs, the progression and
the alternative companion stayed unchanged. Both seeds produced
identical Gold projections, program bytes and summaries.

This does not establish the actor's starting class, complete option
history, intervening grants from other sources, ownership, equipment
in use, mastery, AC, attack totals or any untrained penalty. The
worker must retain overlapping contributors and uncertainty. A
missing class contribution cannot disprove an independently observed
proficiency. No Buddy activation or catalog promotion in this step.

## Reproduce

Complete the [prior replay](../rank_alternative_change_worker/README.md#reproduce)
at a0bb324. Retain its inputs, outputs and worker. Use DungeonOverMind
f8b0c3f5 and this RulesIngestion revision.

```bash
export GTOLD="$OUT/rechoice93" GTINDEX="$OUT/gear-training-index.csv"
git show a0bb324:evals/semantic_lifting/srd_effects/catalog.csv > "$GTINDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_equipment_training
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_equipment_training.study "$OUT/gearTrain$seed" || exit 1
  cmp "$OUT/gearTrain$seed/summary.json" "$d/summary.json" || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/gearTrain17/$f" "$OUT/gearTrain93/$f" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 29df87f13d44fd9ea99633a9 and 7ccfff4e9c883984d3c68067.
