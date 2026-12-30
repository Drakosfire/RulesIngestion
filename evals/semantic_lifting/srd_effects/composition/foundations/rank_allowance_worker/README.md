# Verified limits through the progression worker

[Printed controls](../rank_allowances/README.md) · [Plan](plan.json) · [Receipt](summary.json)

[RulesEngine #116](https://github.com/Drakosfire/RulesEngine/pull/116) matched
the source trace on the two development and six transfer columns.
All 240 single ranks and 25,080 ordered pairs agree, including six
unavailable ranks and 272 pairs with two independently owned limits
under one heading. Restart and reversed order preserved both owners.
The previous release declined the new question. Ten invalid requests
failed. Changing one byte of the program prevented startup. The worker
kept earlier class save, advancement and entry answers.

The worker knows the current limit from the local progression row.
Remaining uses, eligibility, payment, rest handling and other effects
require separate evidence. No new complete feature or spell.

Start with [the historical host](../rank_training_worker/README.md)
and [the source inputs](../rank_allowances/README.md#reproduce).
Use DungeonOverMind 4dd7104b and RulesEngine bb0b363. The historical
host supplies the old bundle. Set RCF to the frozen funding file.
Run in a clean RulesEngine checkout and keep generated files private.

```bash
export RCPROGRAM="$OUT/allowances93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_allowance_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/allowanceReplay$seed" || exit 1
  cmp "$OUT/allowanceReplay$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/allowanceReplay17/observed.json" "$OUT/allowanceReplay93/observed.json"
```

Receipts bcedb3ae4a9ed92ae20f5b5b and 023bc436d44b092bd8fc4eda matched.

Set `SRD_ALLOWANCE_GOLD="$OUT/allowances93/projection.gold"` in the
catalog build. To replay this stage alone, call catalog.rank_allowances
on catalog.read of RCI and compare catalog.encode with catalog.csv.
All eight related capability fields point at the verified column.
Three retain their earlier first-level funding link. Removing the
new links restores all 5,605 original rows byte for byte.
