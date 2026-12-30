# Derive prerequisite scores before awarding increases

[Compiled increments](../rank_advances/README.md) · [RulesEngine #124](https://github.com/Drakosfire/RulesEngine/pull/124) · [Catalog](../../../catalog.csv)

The earlier [eligibility program](../rank_feat_worker/README.md)
understands prerequisites at acquisition. A transport for supplied
observations cannot explain how those values came to be. Reuse
the starting assignment and check each award against the values
immediately before it. Only then apply the increment. No current
sheet score is an input to this replay.

A Wizard starts at Strength 12 and Dexterity 8. Grappler cannot
supply its own qualifying point. A split increase at level four
moves Strength to 13. At level eight the Wizard can take Grappler
and choose Strength or Dexterity. Both paths qualified. The other
four dimensions were refused. The original five queries still
match before installation, after installation and after restart.
An altered bundle failed admission.

The replay exercised each of the twelve single classes at every
level with deterministic selections, all 21 ordinary allocations,
all 35 eligible Boon axes and 22 negative cases. The two development
controls transfer to another nine grants. Only the selected axis
set and exact shape are applied. We interpreted a cap as clipping
an increase, including a zero gain at the bound, without lowering
a higher existing value. Preserve the requested allocation and
resulting scores separately. Check the class-bound fixed changes
after earlier selections, including a 21 becoming a 25. The shared
modifier table is used after all changes.

These are comparisons of permanent changes from the registered
feat and class evidence. A skipped benefit elsewhere in a feat
does not become executable. No multiclass chronology, replacements,
external adjustments, temporary effects or optional awards are
proved. Unresolved simultaneous awards cannot be ordered by ID.
The catalog links 16 witnesses and its reversal test checks the
previous digest. No top-level execution status changed.

## Reproduce

Use the [compilation setup](../rank_advances/README.md#reproduce),
DungeonOverMind 62a7a84f, RulesEngine 92cc515 as E and Buddy
62cc9be430c2 as AXHOST. Use the Buddy Python environment. Keep
the bundle and raw results local. The initial host script imported
the wrong top-level evals package. Importing the earlier host
expectations from the adjacent directory fixed that before any
measurements.

```bash
export AXPROGRAM="$OUT/advance93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_advance_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_advance_worker.study "$OUT/advanceWorker$seed" || exit 1
  cmp "$OUT/advanceWorker$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/advanceWorker17/observed.json" "$OUT/advanceWorker93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

The first replay on 6075942 (91bff0ae392da6530e816d20 and
039f8e299696b1f26bb3f809) checked the completion flag but missed
a spurious empty next choice. The Buddy editor correctly refused
that reply. [RulesEngine #125](https://github.com/Drakosfire/RulesEngine/pull/125)
stopped inserting a field when looking for optional allocations.
The corrected replay requires exactly the two completion fields
for every finished history. Receipts 963a7017bbc4322e1099b068 and
51eadc4eff732787cadf622a match. All ranks and transfer counts are
unchanged. Require the exact shape of every terminal response when
testing a decision sequence.
