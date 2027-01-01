# One attack with multiple damage components

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/958) ·
[Source audit](../printed_attacks/README.md) · [Single catalog](../../../catalog.csv)

## Goal

Construct one owned attack with independently typed amounts on the same
hit. Start with the Priest Acolyte's mace and Assassin's light crossbow.
Freeze before reading the other 94 candidate records. Require exact source
agreement, a stable body after reopening and unchanged unrelated programs.
Leave payment, mitigation, life transitions and live use to separate checks.

## What transferred

All 94 additional profiles compiled through reviewed Gold changes alone.
The 96 attacks cover 92 owners, 90 melee and six ranged deliveries.
The two runs preserved all 347 earlier programs including the 169 installed
attack profiles, all their proofs and unrelated holds. Together this gives
265 compiled attack lines out of 429. Another 164 need additional semantics.
Only the earlier 169 have service evidence at this stage.

A hit has one owner, target, roll, critical outcome and price. Keep the
ordered amounts inside this offer. A scalar keeps its old representation.
Each member of a list carries its own type, quantity and optional dice.
Four members are fixed, three in first position and one in second. A
critical cannot assume that every member rolls. Repeated types must be
combined before mitigation. One hit must reach HP and life only once.

The Assassin supplies both typed amounts and distances under existing
fields. The Giant Eagle already supplies the ordered amounts. The Spy's
compact map gives totals without dice or order. Its reviewed revision
checks the exact evidence and both amounts, retains the earlier assertion
and adds the printed alternatives. Most actions still needed reviewed
numeric facts. Transfer measures software reuse, not automatic extraction.
A name, similar action, or shared owner never supplies a missing grant.

Receipts `417bd06f61ec6c898341f1bb` and `66e9d8ac2ad7280ae7074657`
produced identical graph, profiles and summary. The offline comparator
checks the two printed clauses independently using the existing single
amount verifier. It never supplies program values. Each of the 96
profiles rejected loss, reordering, duplication, changed type, changed
amount and changed owner after review. A synthetic third amount tests
a repeated type with a different critical multiplier and cost.

## Reproduce

Use the [roster environment](../strike_roster/README.md), point NJOUT to
its verified output, and NSA to the [printed audit](../printed_attacks/README.md)
output. Use DungeonOverMind 3efbcb67 or a successor preserving the
registration. Use unused private output locations on Projects.

```sh
export MXBUD=ab4294db7b616321688f3e639ae87d73c33f4f01
export NJENGINE=cffa430d28556a7938fff5f31382162b62300990
export MXI="$ZZ/before-hit-components.csv"
git show e77bfa66:evals/semantic_lifting/srd_effects/catalog.csv > "$MXI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.strike_components.study "$ZZ/typedHitsA$seed" || exit 1
  cmp "$ZZ/typedHitsA$seed/summary.json" "$F/strike_components/summary.json" || exit 1
done
for file in projection.gold profiles.json summary.json
do
  cmp "$ZZ/typedHitsA17/$file" "$ZZ/typedHitsA93/$file" || exit 1
done
```

Run the owned strike, component and printed attack tests in
`tests/semantic_lifting`. Preserve private source files outside Git.
