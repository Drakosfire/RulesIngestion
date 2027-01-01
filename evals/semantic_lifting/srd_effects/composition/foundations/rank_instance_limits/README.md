## Capacity for independently owned instances

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/897)
and [comparison plan](plan.json) build on [recipient checks](../rank_qualification_worker/README.md).

### Goal

Derive one total limit and a separate per-definition limit for
every bond requirement. Recover the exception from the selected
branch's local rank and feature evidence. Freeze the compiler after
a required, restricted and absent control. Reopen Gold, test the other
255 headings, and compare progression, payments, qualification and
the 174 prior programs against their pinned results. Reject incomplete
relationships. Test different names and numbers outside the SRD.

A subsequent worker comparison must exercise actual occupied
instances, duplicate copies and mixed tracks. Neither proof
authorizes a benefit. Rest, exclusive ownership over time, transfer,
prerequisite loss and ending the bond remain separate checks.

### Findings

The limit rule and feature already had source-backed numbers.
The missing relationship was the scope of the substitution.
Replacing the total leaves the per-definition constraint intact.
One override is supported. Competing replacements are refused until
their precedence has evidence.

A required amulet, a restricted staff and a bag without a requirement
defined the control set. After freezing both the adapter and compiler,
the remaining 255 headings needed no additional declarations. All
138 further requirements received a binding and 117 more headings
stayed unbound. Absence from this port proves nothing about the
availability of other benefits. The exception is earned on the
Thief branch at Rogue rank 13. A combined level cannot stand in for it.

The [measured run](summary.json) preserved all 174 programs, the
progression, payment and recipient bytes and refused twelve mutations.
Receipts `78828de6f0d19fb88182b69f` and `f2e84fc3c427d776900c5867`
agree. Tests cover an unrelated vocabulary with a six-instance total,
two per design, and a rank-five increase to eight. The single catalog
is unchanged pending the worker comparison. No execution promotion.

### Replay

Repeat [recipient setup](../rank_qualification_worker/README.md)
using DungeonOverMind 8df886b8. Keep R, E, QWD, QWB and ATCTRL from
that setup. From RulesIngestion with a fresh output directory run

```sh
export F=evals/semantic_lifting/srd_effects/composition/foundations
export LCI="$OUT/instance-limit-index.csv"
git show 5880546:evals/semantic_lifting/srd_effects/catalog.csv > "$LCI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_instance_limits.study "$OUT/limits$seed" || exit 1
  cmp "$OUT/limits$seed/summary.json" "$F/rank_instance_limits/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```
