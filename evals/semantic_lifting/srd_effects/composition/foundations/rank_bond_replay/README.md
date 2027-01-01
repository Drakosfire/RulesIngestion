# Dated attunement replay

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/929) ·
[Earlier evidence](../rank_earned_recipients/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Reproduce each supported start and voluntary release with the same
recorded observations and separately reconstructed Players and Combat
views. Check repeated submission, corrected rest evidence, incomplete
knowledge and transfer. Use the five earlier controls first. Freeze
the installed worker, Buddy and the compiler. Compare the other 253
headings. Keep the proof of a decision separate from durable storage,
event ordering, eligibility for a benefit and actual benefit execution.

### Results per reader

Both transfer orders matched. Out of 258 headings, 118 had no
attunement control. For each of the other 140, the same saved actor
and position supported one start and one voluntary release in separate
observations. Marking the active set incomplete held 140 starts as
unknown. Correcting the hour to 59 minutes blocked all 140 starts.
Recording a block prevented all 140 voluntary releases.

Each of those 700 observations matched its original response on a
second submission and again after rebuilding the actor and inventory
and decoding the serialized request. The five changes to session,
placement, World binding, reader context and sheet revision produced
700 stale submissions. Separately, session 9 transferred every focused
copy. The old holder lost the reference and the old submission was
rejected. The focus remained the same graph copy even when labels
were identical. For the alternative that depends on an active item,
only the other active copy supplied the evidence.

Use the observations needed by the worker and the identities of the
actor, copy, source and fictional position to reproduce a decision.
The submission token cannot be the durable identity. It changes
between Players and Combat and after the inventory head advances.
Recheck the available evidence when restoring state. A custody change
is a reason to withhold the old projection. It does not prove a rules
event such as another actor completing a rest.

These are synthetic component and worker comparisons. No database
write, crash recovery, durable Undo or passage of fictional time was
simulated. Release uses an observed active set, not a database write
from the earlier start. The earlier worker comparison already covers
replacement, death and separation. This replay does not add benefits.
All 174 prior program bodies matched. Only evidence annotations on
140 rows changed. No definition gained completion credit.

### Reproduce

Use the [earned recipient setup](../rank_earned_recipients/README.md)
with DungeonOverMind 42e40cf4, Buddy 0e7e153f, RulesEngine 12b844c and
the same joined Gold file. Set QJF to the relative foundations path
for rank_earned_recipients and IVF to rank_active_items. Set JAI to
the unmodified catalog at 30262a3. Use fresh directories on Projects.

```sh
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_bond_replay.study "$ZZ/bondProofA$seed" || exit 1
  cmp "$ZZ/bondProofA$seed/summary.json" "$F/rank_bond_replay/summary.json" || exit 1
done
```

Offline receipts d04c1a09f269ff4961ebd12a and 9665ddfd93a2452f2a16d00b.
No inference or provider charges.
