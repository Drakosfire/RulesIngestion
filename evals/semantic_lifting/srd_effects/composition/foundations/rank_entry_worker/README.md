# Prospective score requirements

[Plan](plan.json) · [Independent expectations](../rank_entry/README.md) · [Measurements](summary.json) · [Catalog](../../../catalog.csv)

Both runs (`707a05ce90c8f44d86963a0e`, `cf344720391f5c6d69602d6c`)
matched all 786,048 printed expectations. The Buddy process sends one
request per nonempty proper set of held tracks and score mask. For each
missing track the worker evaluates its requirements alongside **all**
current tracks. This preserves an important distinction. A candidate's
own criterion can pass even though a held track's criterion fails.

The 4,094 sets × 32 masks give 131,008 requests. Each yields between
one and eleven decisions. Packing them by candidate, subset size, held
keys and mask order reproduces the independent digest. No partial
answer counts. Both old and new programs also matched the 25,320
single and paired coordinates and 59 threshold checks. The previous
program refuses a score request. A modified artifact fails at startup.

Missing evidence can still settle a group when a known alternative
passes or a required score fails. Other unresolved results remain
unknown. At the overall cap there are no candidates. These checks
establish one prerequisite at the observed scores. They cannot certify
a character's history, grant a level, or choose a class.

## Reproduce

Use the [source replay](../rank_entry/README.md) and exported Python
environment with DungeonOverMind 128a5baa, RulesEngine c66d5ba as E
and a clean Buddy e120292983c5534237afafd82c027af86174e6b1 as ENTRYHOST.
Keep the private outputs local. Set PRANK to the prior rank_axes program.
From RulesIngestion run

```bash
export ENTRYG="$OUT/et17c/projection.gold" ENTRYPROGRAM="$OUT/et17c/program.json"
export ENTRYINDEX="$OUT/entry-index.csv"
git show 1c203bd:evals/semantic_lifting/srd_effects/catalog.csv > "$ENTRYINDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_entry_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/ew$seed" || exit 1
  cmp "$OUT/ew$seed/summary.json" "$d/summary.json" || exit 1
done
```
