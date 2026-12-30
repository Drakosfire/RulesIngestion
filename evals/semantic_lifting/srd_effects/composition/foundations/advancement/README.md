# Advancement table verification

[Single catalog](../../../catalog.csv) · [Baseline](../components/README.md) · [Measurements](summary.json)

The initial class comparison verified rank, proficiency and feature text.
The first-level reader consumes only the first row. Extend the source
control to the remaining columns before deriving later capabilities.

| Printed input | Tables | Rows | Cells | Printed dashes |
| --- | ---: | ---: | ---: | ---: |
| Class progressions | 12 | 240 | 2,460 | 475 |
| Total level and XP | 1 | 20 | 60 | 0 |
| Combined caster slots | 1 | 20 | 200 | 72 |
| All | 14 | 280 | 2,720 | 547 |

All cell values agreed. The first pass normalized punctuation and rendered
zero slot entries as dashes to compare the legacy vector. That approach
cannot distinguish an unavailable tier from a printed zero. The verified
projection preserves each dash's coordinate. It checks the original value
at that coordinate and leaves the original table intact. The source
comparison checks printed column names, order, row boundaries, wrapped
feature names, slot tier labels and citations on the physical page.
The reopened graph returns unavailable cells as null and preserves
all other values in their original types. Only the printed feature names
are compared here. They cannot grant a rule by themselves.

Use the class's uses_progression relationship for a class rank. Keep
character advancement on the total-level axis and spell slots on the
combined caster axis. A character can have different values for all three.
This check does not decide which ranks a character may take, derive a
multiclass caster level, infer known spells, pay costs or change a sheet.

## Reproduce

Replay the [component baseline](../components/README.md) with the pinned
SRD and environment. Set M to DungeonOverMind at 9c88d5c1 and keep OUT
private. From RulesIngestion run

```bash
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
export DUNGEON_RESEARCH_ROOT="$M" LG="$OUT/cc17/projection.gold" LI="$OUT/marked.csv"
git show 7335977:evals/semantic_lifting/srd_effects/catalog.csv > "$LI"
d=evals/semantic_lifting/srd_effects/composition/foundations/advancement
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/lv$seed" || exit 1
  cmp "$OUT/lv$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/lv17/projection.gold" "$OUT/lv93/projection.gold"
python -m pytest -q tests/semantic_lifting/test_h4_{advancement,components,definitions,catalog}.py
```

In the [single catalog](../../../catalog.csv), filter roles by
`progression|`. Each of these 14 existing records shows its rank axis,
cell count and printed dashes. The shared renderer checks the digest of
this receipt. [Rebuild instructions](../components/README.md#reproduce)
verify the prior projection and this update together.

Both seeds produced identical output. Keep raw artifacts private.
No compiler, engine or live behavior changed.
