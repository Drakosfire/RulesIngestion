# Spending and recovery with progression inputs

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/741)
and [source comparison](../rank_funding/README.md) precede this worker
replay. The same 25,320 coordinates produce the same independent trace.
They are inputs to quantity calculation. They do not establish that
a character owns all the grants used to test a coordinate.

All eight original grant queries retain their first-level answers.
Across the twenty ranks, the worker exercised the two controls forty
times and three transfers sixty times. Each spent one use, rejected
an empty, unknown or above-limit balance and preserved account identity.
The 200 capped healing checks varied every d10 face at every rank.
A separate check per rank left room to observe the entire gain.
Temporary HP kept or replaced an existing pool by explicit choice.
All 160 supported rest cases passed from zero. Partial restoration
requires an observation. Full restoration can resolve an unknown.

## Release boundary

The first run failed before the first new query. The character
binding manifest pins the funding file. Regenerate that reference
alone, verify both complete manifests and require the same progression
digest used by the compiler. Never disable binding checks. The worker
installs the exact bytes it verified. Roll back the whole release.
The preliminary replay then passed. The final replay also checked
a missing manifest, alongside a stale manifest and a mismatched
progression. Fifteen invalid cases failed closed. The mixed-rank
response survived restart.

Prices and outcomes still use the existing funding path. Additional
tier and ritual alternatives without a verified scaling relation
stay unavailable above first level. Rage is a manual effect. The
payment check for a mark exercises its initial activation only.
Tactical Shift and other dependent consequences need separate
eligibility checks before host adoption. Nothing here promotes a
whole ability, modifies a balance in Buddy or changes a live pin.

## Reproduce

Start with [the source comparison](../rank_funding/README.md#reproduce).
Use DungeonOverMind a0545099, RulesEngine 5428ae4 and a detached Buddy
host at b737022c6c18. Keep the existing Python environment, Cargo lock,
source graph, manifests, generated bundles and receipts local.

```bash
export E=/path/to/RulesEngine HPHOST=/path/to/detached/Buddy
export RFPROFILE="$OUT/rank-funding93/funding.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_funding_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_funding_worker.study "$OUT/fundingWorker$seed" || exit 1
  cmp "$OUT/fundingWorker$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/fundingWorker17/observed.json" "$OUT/fundingWorker93/observed.json"
```

Final receipts d17052568217046c3f71cd39 and db4c2aaaea9b432fe3628c8a.

The [single catalog](../../../catalog.csv) appends funding replay
links to the five sources. To reproduce this stage, call
catalog.rank_funding on catalog.read of RFI and compare catalog.encode
with the checked-in file. Removing these links restores all previous
5,605 rows including earlier funding and capacity references.
