# Replaying growth in the worker

[Plan](plan.json) · [Receipt](summary.json) · [Compiler](../rank_growth/README.md)

The host submits only rank vectors and observations. The printed
reference stays outside the worker. Both seeded runs matched all
240 single ranks, 25,080 ordered splits, 360 score checks and 3,060
rolled gains. Twelve low fixed gains remain unresolved. All three
incomplete observations retained earned dice. Five mixed gain checks
passed and fifteen invalid requests failed. The old program declined
the request and restart reproduced the result.

Keep starting source independent of presentation order. Keep a roll
attached to the class awarding the die. The first award does not take
a roll. Equal faces share an earned pool even across classes. A pool
says nothing about how many dice are left. This proves a constant
score comparison only. History, separate benefits, balances and
current HP stay outside it. All prior traces through branch milestones
matched. No additional completed actions.

## Reproduce

Use the [compiler procedure](../rank_growth/README.md#reproduce) with
DungeonOverMind 18d8cc8c, clean RulesEngine 6948683 and a clean Buddy
checkout at b737022c6c18 for HPHOST. Preserve the programs and windows
from the [branch replay](../rank_branch_worker/README.md#reproduce).
The host carries BRPROGRAM. Reuse the prior harness with CPROGRAM as
its separate refusal control. Keep both runs on the same Cargo target.
Receipts 5d29c572833c39c94e6862b3 and f5ff1ac26615c88f5e451207.

```bash
export HPPROGRAM="$OUT/growth93/program.json" HPG="$OUT/growth93/projection.gold"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_growth_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/hpw$seed" || exit 1
  cmp "$OUT/hpw$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/hpw17/inputs.json" "$OUT/hpw93/inputs.json"
cmp "$OUT/hpw17/observed.json" "$OUT/hpw93/observed.json"
```
