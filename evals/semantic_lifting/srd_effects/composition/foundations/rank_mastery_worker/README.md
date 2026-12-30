# Qualifying selections against current grants

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/819) ·
[Compiler](../rank_mastery_domains/README.md) ·
[Worker](https://github.com/Drakosfire/RulesEngine/pull/139)

Use the earned heading to find the grant. Class rank determines the
limit. Total rank supplies the proficiency bonus. The sealed domain
already distinguishes intrinsic item restrictions and class training
requirements. A recorded source needs a complete distinct selection.
An omitted source contributes nothing. Retain each owner separately
and combine the granted definitions by item identity.

## Findings

Run Fighter and Rogue first, then the three other classes on the same
worker. Across the 100 ranks, rotate each of the 3,220 starting item
memberships into a complete selection. These are witnesses per item,
not all possible subsets. On the 161 first-level checks also compare
the original installed selection response to the same expected choices.
Check all 25,080 ordered two-track rank splits with picks unanswered.
These tests establish the menus and capacity independently of score
prerequisites. A Cleric's Protector grant makes two additional test
weapons available to a Rogue even without first class evidence. Removing
it in the same configuration invalidates that selection. Exercise each
Rogue level 1–19 with the second track at rank one.

Across the replay 161 exchange probes succeeded. This includes repeated
witnesses where the full exchange and the maximum exchange coincide.
Use the same observation and contributing sources on both sides. Change
one or two entries as authorized. In the mixed example both grants first
contribute two common choices. Replacing the Rogue selections preserves
the Fighter grant on both, and the additional common choice has both
sources. No exchange mutates the starting state or records a rest.
The 802 refusals include incomplete sets, duplicates, foreign picks,
unsupported events, missing evidence and damaged or absent bundles.

All earlier traces and 174 programs matched. Only related_capability
changed for 62 of the 5,605 catalog entries. No additional weapon effect
is counted as executable. The item port still needs a matching accepted
selection, ready item, supported tactical effect and turn context.
Never assign an unscoped field to a source by order.

## Reproduce

Complete the [domain comparison](../rank_mastery_domains/README.md#reproduce)
at fb21bfe. Preserve all its inputs including the original AB bundle.
Use RulesEngine 208893a and DungeonOverMind 6654bf86 with this revision.

```bash
export GMPROGRAM="$OUT/mastery93/program.json" GMGRAPH="$OUT/mastery93/projection.gold"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_mastery_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_mastery_worker.study "$OUT/masteryWorker$seed" || exit 1
  cmp "$OUT/masteryWorker$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts f353c992af5f2c8a123fad8b and 0152699bf8d825476c8e1422.
