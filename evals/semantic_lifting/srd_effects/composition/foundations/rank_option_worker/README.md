# Qualified option contributions · H4

[Compiler control](../rank_option_contributions/README.md) → RulesEngine #140
(c0fdf1b), DungeonOverMind #829. The same frozen program and transport
processed Cleric Thaumaturge and Druid Magician. Each grants one additional
cantrip on its own list and qualifies a Wisdom bonus on specified Intelligence
checks. Absence of Wisdom leaves the amount unresolved. Choosing the other
order gives neither benefit.

Both seeds matched on the full observation and summary. The run preserved the
earlier worker observation and checked 174 prior program identities, 40 single
class ranks, 360 list membership witnesses inside complete rosters, 1,240
score cases including missing scores, 190 legal two-class rank splits in
both orders, and 244 refusals. Splits prove independent limits and separate
check contributions. They do not enumerate every possible joint roster.

A printed count alone rejected a valid expanded list. Adding to a global
allowance would let the other owner spend it. Qualify the selected option
before validating the owner's roster and keep the printed baseline intact.
Preserve both Arcana sources without deciding stacking. Overlap resolution,
replacement history, spellcasting, rest and live sheet admission remain
separate. The nine catalog links record evidence only.

## Reproduce

Use the [mastery worker](../rank_mastery_worker/README.md) and compiler
control replay environments, including the frozen Buddy host at f8d6db71
and the registered prior artifacts. Point the engine checkout at c0fdf1b
for this run. Use fresh output directories. From RulesIngestion run

```sh
export GMTRACE="$OUT/masteryWorker93" OCPROGRAM="$OUT/options93/program.json"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_option_worker.study "$OUT/optionWorker$seed"
  cmp "$OUT/optionWorker$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_option_worker/summary.json
done
cmp "$OUT/optionWorker17/observed.json" "$OUT/optionWorker93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```
