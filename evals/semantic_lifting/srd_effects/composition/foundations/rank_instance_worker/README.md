## Observed instance capacity

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/899)
continues [compiled limits](../rank_instance_limits/README.md).
Verify total occupancy and per-definition copies for the same recipient
at the same observed instant. Resolve the exception through progression,
including an unresolved relevant branch. Check the three controls first,
then the other 255 headings with the binary frozen. Exercise all ordered
pairs of distinct tracks and positive local ranks summing to at most 20.
These are rank coordinates, not claims that a particular character meets
all multiclass prerequisites.

The host supplies observed active instances and completeness. The
worker evaluates capacity and recipient eligibility separately.
A free slot cannot establish ownership, complete a rest or confer
a benefit. No grant, write, transfer, removal or deployment.

### Results

[RulesEngine 147](https://github.com/Drakosfire/RulesEngine/pull/147)
uses a pinned optional input joined to the same progression and
recipient bytes the worker already reads. The observed active list
is scoped to the actor and time by the host. The worker checks
identity consistency, independent counts and branch evidence.
A pending choice cannot support an increased limit. A known full
set or repeat copy can still block an additional instance even
when some observations are missing.

All 258 headings compared. After three controls, the unchanged binary
handled 255 more. Among the 140 definitions requiring a bond, each
had nine cases covering empty to overfull, the same instance,
another copy and partial evidence. The other 118 remained unspecified.
Only the 140 capacity evidence cells changed in the single catalog.

The rank comparison covered 240 single-track coordinates and
12 × 11 × 190 ordered two-track splits. The exception applied on
616 splits, exactly 2 × 11 × (7 + 6 + 5 + 4 + 3 + 2 + 1). Each also
refused another copy. Eight unrecorded relevant branch choices left
the total unknown. Verified the 789 existing recipient responses,
20 threshold lookups, 174 earlier programs and directed payments.
Fourteen negative probes include missing and corrupted bundles.

The first harness passed the active list twice while constructing an
invalid request and stopped before scoring. Separate raw malformed
inputs from the normal list builder. The repaired comparison passed
twice. Further probes repeated copy rejection for all 616 splits and
checked each single-track coordinate. No reader or compiler changed.

### Replay

Use [the capacity compiler setup](../rank_instance_limits/README.md)
through limits93. Use DungeonOverMind a7c0782b, RulesEngine ac44360,
and RulesIngestion 07d77f4 for the pinned catalog input. Keep all
previous variables. From the RulesIngestion checkout with this runner
and a writable Projects output directory run

```sh
export LCF="$F/rank_instance_limits" LWD="$OUT/limits93" LWBASE=f2bb1bb
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_instance_worker.study "$OUT/workerLimits$seed" || exit 1
  cmp "$OUT/workerLimits$seed/summary.json" "$F/rank_instance_worker/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Final receipts `a0e720cd0c14ae84ce99803a` and `e9292c6a346cf1a191178d90`
match the [published summary](summary.json).
