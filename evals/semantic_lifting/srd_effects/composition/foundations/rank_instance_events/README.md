## Observed intervals on the common worker

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/904)
follows [the compiled relationship](../rank_instance_lifecycle/README.md).

### Goal

Return a read-only decision on a named actor, item instance and
observed interval. Recompute recipient and capacity with their
existing readers. Test all five exits, the boundaries of uninterrupted
separation, missing observations, interruption and separate
identification before comparing all other headings. Verify a second
configuration and keep actor writes and benefits on hold.

### Findings

[Worker 148](https://github.com/Drakosfire/RulesEngine/pull/148)
recomputes recipient and capacity from the same observation. The three
controls and remaining 255 headings produced 3,842 decisions. There
were 140 starts, 581 ends, 280 retained bonds, 1,841 blocked requests,
882 unknowns and 118 unspecified. All 140 definitions exercised death,
voluntary release, another actor establishing the bond and continuous
separation. The 21 restricted headings also exercised prerequisite
loss. Positive qualification facts are synthetic and drawn from the
earlier independently checked selectors. They do not prove a sheet
can supply these observations.

Check the strict boundary before running an elapsed timer. At 100 ft
for 1,440 minutes the bond held. At 101 ft it held for 1,439 and
ended at 1,440. Unknown contact, identification history, interruption
coverage, block state or ongoing separation stayed unresolved where
relevant. A known mandatory end survived a voluntary block. Reusing
one rest to learn and establish the bond failed.

The first Rust test build rejected borrows held by untyped closures.
Typing the test arguments fixed it. Both registered replays matched
the previous capacity decisions and 20 rank thresholds. All 174
prior programs persisted. The worker only proposes transitions.
The host must distinguish instance IDs from a count of like items,
preserve interval identity across retry, and order custody changes
and simultaneous events before writing or projecting benefits.

### Replay

Use the [compiler setup](../rank_instance_lifecycle/README.md) with
DungeonOverMind bbb5fcac, RulesEngine 9505d80, and the previous
catalog index at LTI. From RulesIngestion run

```sh
export LTF="$F/rank_instance_lifecycle" LXD="$OUT/bondTerms93" LXBASE=ac44360
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_instance_events.study "$OUT/bondWorker$seed" || exit 1
  cmp "$OUT/bondWorker$seed/summary.json" "$F/rank_instance_events/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts `ec92212061fd6bb6a09c8b1a` and `da58f67340ec660d630d9a39`
match the [published summary](summary.json). Only the 140 capacity
rows acquired an evidence annotation. No execution status changed.
