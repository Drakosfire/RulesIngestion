# Independent choices inside a paid action

[Preflight](https://github.com/Drakosfire/DungeonOverMind/pull/978) ·
[One catalog](../../../catalog.csv) · [Earlier roster](../repeated_roster/README.md)

Bandit Captain and Drider exercise two and three uses. Both and all 12
transfers produce one parent each, with a count and a map of allowed
child identities to program digests. An existing single-child offer
retains its original encoding. Each child has its own independently
compiled price, range, defense and damage. The parent pays once.
Compilation establishes a choice domain. It cannot establish live use.

### Evidence

Of 133 remaining sequences, 14 permit free choice among installed
children. Eight enumerate complete order lists in Gold. Six need
explicit counts and child sets anchored at reviewed positions. All
already reference their children. A list of equal-length distinct
tuples over the same alphabet is complete exactly when its size is
the alphabet size raised to the tuple width. Comparing the possible
orders here independently recovered 40 orders for ten doubles and
32 for four triples. The reader does not generate a program for each
path. Require the full domain. One allowed order or a fixed quota
cannot authorize free choice.

The first control failed. The Bandit Captain starts on page 261 but
the action on page 262 refers to its continuation. Use that continuation
only if its unique contextual evidence points at the printed owner,
both sections link every action, all components belong to the same
printed definition and the revision matches. Preserve these relationships
in the proof. A second run exposed an unclassified missing-owner failure.
An absent owner now yields a specific rejection. No text similarity or
entity alias table participates.

Both traversals preserved all 491 earlier programs, including the
313 installed offers. All 98 mutations were refused. Keep the 119
other sequences held. In particular, Unicorn and Xorn specify required
mixes. The current contract cannot enforce those quotas. No model calls.

### Reproduce

Start from the [repeated roster environment](../repeated_roster/README.md)
with its previous checkout for that step. Keep the private source and
projection paths. Use the present checkout for these commands, with
DungeonOverMind 4164f1a5 or later. MUOUT contains the earlier roster
and MQOUT the matching projection. Use a fresh private output root.

```sh
set -e
export CAI="$ZZ/pre-choice-offers.csv"
export MUENGINE=65ab1e1b817e81836adcc3729f61f63edbc83556
export MUMERGE=18fb3e3efbb0fc8b2d226c0fecc5e273d1601408
git show 38dd0de2:evals/semantic_lifting/srd_effects/catalog.csv > "$CAI"
git show 38dd0de2:semantic_lifting/repeated_offers.py > "$ZZ/before-choice-reader.py"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.choice_offers.study "$ZZ/choices$seed"
  cmp "$ZZ/choices$seed/summary.json" "$F/choice_offers/summary.json"
done
for file in parents.json projection.gold
do
  cmp "$ZZ/choices17/$file" "$ZZ/choices93/$file"
done
```

Receipts c907eede0465f955de0352cd and 8a63e4dfa41be408067f6873.
