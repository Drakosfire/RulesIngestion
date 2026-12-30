# Proposed ordinary lists

[Registration](plan.json) · [Receipt](summary.json) · [Gold](../rank_changes/README.md)

A class change is a comparison between two complete observed sets.
A larger allowance opens new places. Only choices removed from the
old set count against the change limit. Never compare the counts
alone. Order has no effect. An over-limit list is distinguishable
from a malformed list or missing evidence. The source and resulting
rank are explicit. Each previous list must fit the previous local
ceiling, even when a shared pool can pay for higher tiers.

The worker compares choices through the existing progression port.
For a collection source supply witnesses for the selected members
on each side. Missing evidence does not authorize any choice.
These witnesses cannot establish a whole library, how it was
acquired, whether a rest happened or a saved revision is legal.
No automatic grants, cantrip swaps or cross-list exceptions enter
these sets. A valid base set alone cannot authorize a cast.

## Measurements

The same worker handled eight starting lists, 152 advances and
160 refreshes. Every one of 11,188 ordinary leveled source, rank
and option combinations appeared in a proposed list. These are
coordinates, not distinct spells or an exhaustive enumeration of
lists. Systematic changes gave 6,315 within budget and 3,945 over
budget, excluding entry checks. Another 3,481 invalid proposals
were rejected. 296 paired cases retained the answer in both
orders. Reversing the selected members cost zero replacements.
Every previous trace matched, including 54,240 source decisions.
This verifies a stateless comparison. No additional action credit.

## Reproduce

Use the [registered graph inputs](../rank_changes/README.md#reproduce).
Set M to DungeonOverMind 1e8c11f9, E to clean RulesEngine a594308
and CHHOST to clean Buddy b78b9b1d8a38. Retain SPROGRAM,
POOLPROGRAM and ENTRYPROGRAM for rollback and parity. Run in the
same project environment. Both observed outputs matched. Gate
receipts were b76667364f8d05a4185cd896 and f83f99a08d6a6d301f39565a.
No remote provider. Timing was outside the comparison.

```bash
export CHG="$OUT/change93/projection.gold" CPROGRAM="$OUT/change93/program.json"
export CHWINDOWS="$OUT/change93/windows.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_change_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/chs$seed" || exit 1
  cmp "$OUT/chs$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/chs17/observed.json" "$OUT/chs93/observed.json"
```
