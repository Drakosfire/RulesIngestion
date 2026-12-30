# Starting order, advancement gains and Hit Dice

[Goal](plan.json) · [Source proof](summary.json) · [Prior replay](../rank_branch_worker/README.md)

The first-level actor projection already reads the starting table.
The shared vitality formula accepts a supplied die. Neither derives a
second level, the initial class of a multiclass character, or earned
dice by type. Use the entry links, including the class trait table
and the separate rule for joining the class later. Seven entry rules
state the die directly. Four list the core trait and one lists a
grant with a trait source. Verify both independent links before using
the class table. The starting table and trait die agree for each class.

## Scope

Apply the starting value exactly once to the initial class, then the
later gain for every other rank. At a constant score of 14 the printed
reference is 18 base HP for Fighter then Wizard, 16 for the reverse.
Both earn one d10 and one d6. A sorted rank vector loses that distinction.
Never use printed ordering as history. Keep equal-sized dice together,
and separate capacity from unspent balances.

A rolled gain has an explicit minimum. The evidence for applying that
minimum to a fixed gain is unresolved. The reference therefore holds
12 of the 360 second-level score cases. Do not clamp those silently.
No current HP, rolled history, retroactive change, species or branch
adjustment follows from these base figures alone.

The first comparison stopped because the progression policy did not
yet declare the new field. The reviewed policy now names it and keeps
rejecting other extensions. The production compiler matched both
printed tables and all score bands. Two sources ran separately before
ten more joined. The independent reference produces 240 single ranks,
25,080 ordered pairs, 360 score cases and 3,060 roll cases.
These are expected decisions for the worker comparison. Eight damaged
joins were refused. All 174 prior action bodies and prior progression
fields matched. No additional completed actions.

## Reproduce

Use the [previous inputs](../rank_branches/README.md#reproduce) and
DungeonOverMind 747e5337. Receipts 77c758b8733f0a8a52831041 and
68672a586950347d39597431 matched byte for byte on the derived files.
Retain private source and output locally.

```bash
export BRG="$OUT/branches93/projection.gold" BRPROGRAM="$OUT/branches93/program.json"
git show 775d138:evals/semantic_lifting/srd_effects/catalog.csv > "$OUT/growth-index.csv"
export HINDEX="$OUT/growth-index.csv"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_growth
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_growth.study "$OUT/growth$seed" || exit 1
  cmp "$OUT/growth$seed/summary.json" "$d/summary.json" || exit 1
done
for file in projection.gold program.json
do
  cmp "$OUT/growth17/$file" "$OUT/growth93/$file" || exit 1
done
```
