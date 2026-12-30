# Source choices in RulesEngine

[Worker receipt](summary.json) · [Source](../rank_selections/README.md) · [Registration](plan.json)

The worker returns a separate ceiling, base preparation limit, cantrip
limit and option set for each ordinary source. The key identifies the
definition and the label is for presentation only. A missing option
is outside that ordinary source. Neither absence nor a tier mismatch
rules out an independent grant. A collection requirement remains
unresolved until ownership is established.

The two runs reproduced all 54,240 source decisions, 53,769 capacity
inputs, 786,048 score decisions and 25,379 coordinate checks. Mixed
owners in both orders kept the same local options as their single
class controls, including the ambiguous combined rank. The previous
program refused the new request. Altered bytes failed admission.
Eight malformed inputs failed. The first request replayed after restart.
The comparison does not assess acquisition history, replacements,
special grants, the contents of a book or an actual prepared roster.

## Replay

Use the [source comparison](../rank_selections/README.md#reproduce).
Set M to DungeonOverMind 17084470, E to clean RulesEngine 6f7427e
and SHOST to clean Buddy 3dd0ea48c06a. Keep ENTRYPROGRAM and
POOLPROGRAM from earlier runs. Keep the local output private.
Gate receipts were 5d0fb5cde5cc7b7e4edf96a7 and e51c32e06e2760ffd53ba7d1.

```bash
export SGOLD="$OUT/sel17/projection.gold" SPROGRAM="$OUT/sel17/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_selection_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/sw$seed" || exit 1
  cmp "$OUT/sw$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/sw17/observed.json" "$OUT/sw93/observed.json"
```
