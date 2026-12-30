# Training when adding another class

[Goal](plan.json) · [Registration](https://github.com/Drakosfire/DungeonOverMind/pull/773) · [Evidence](summary.json)

The core table supplies the menu. The entry paragraph controls
how much the new class grants. Giving a joining Rogue the initial
four skills would overstate the grant by three. Zero choices also
needs evidence. Nine of the twelve paragraphs give no additional
skill or tool proficiency. A missing entry must stop construction.

## Derivation and limits

Reuse the existing later training basis and the entry source for
each class. Bind the menu from the original training table or a
reviewed tool family. The source supplies the choice count. A fixed
award requires a singleton family. Keep an explicit scope for each
class, including those with no applicable terms. Preserve the old
grant program digest so saved single-class choices keep their meaning.

Bard supplies one of 18 skills and one of ten instruments. Rogue
supplies one of ten skills and fixed Thieves’ Tools. With the same
binder, Ranger supplies one of eight skills. The other nine transfer
cases confirm empty scopes. The 47 alternatives across five terms
include one fixed value. They are neither 47 independent grants nor
a count of complete characters. The print check reads the twelve
paragraphs and compares the old skill menu reader, tool labels and
fixed status with the result. All 174 existing programs matched.
Deleting or redirecting each of the 17 edges failed in all 34 cases.

The first comparison reported a plural measurement name. The gate
rejected it. Restoring the registered singular name left the gate and
experiment unchanged. Accepted receipts 82e631a4b7bbbbe889fbe08a
and 097bc42594ded9089d514c98 produced identical bytes. No runtime,
armor, weapon, item use or new complete feature credit here. The
next check must bind entry to first arrival and schedule each local
upgrade at its earned level, including returns.

## Reproduce

Use the [mixed history inputs](../rank_mixed_history/README.md#reproduce)
and DungeonOverMind ebe8d649. Use fresh private output paths.

```bash
export JTI="$OUT/mixed-history-index.csv"
git show 9d7a775:evals/semantic_lifting/srd_effects/catalog.csv > "$JTI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_joining_training
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_joining_training.study "$OUT/terms$seed" || exit 1
  cmp "$OUT/terms$seed/summary.json" "$d/summary.json" || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/terms17/$f" "$OUT/terms93/$f" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```
