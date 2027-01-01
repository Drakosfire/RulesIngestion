# Retained allowances across a change

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/871) ·
[Worker](https://github.com/Drakosfire/RulesEngine/pull/141) ·
[Prior observation](../rank_option_worker/README.md)

An extra choice changes the capacity at both ends. Applying it only to
the current list rejects the earlier correct count. Taking an arbitrary
member out of each list can hide a replacement. Instead the worker
checks the same source selection at each rank, adjusts temporary copies
of those two rows and compares the full sets with the existing policy.
No new compiler, graph, grant or spell identity was needed.

Cleric Thaumaturge was the control. Druid Magician transferred without
any code change. These are the two local option allowances on the pinned
graph. The SRD clauses cover a cantrip on a level gain in that class.
[Earlier work](../rank_cantrip_changes/README.md) deliberately normalized
six replacement events. The normalized event alone cannot tell whether
a particular grant is in scope. Check both the printed wording and the
source restriction on the Gold relationship before extending the bundle.
Sorcerer, Warlock and Wizard use narrower feature language. Foreign lists
and changed grants remain outside this comparison.

For example a Cleric with the same choice goes from four cantrips at
level 3 to five at level 4. Keeping four and adding one costs zero
replacements. Keeping three and choosing two costs one. Keeping two and
choosing three is over the limit. A refresh at the same level permits
no cantrip swap. Ordinary prepared spells use their own policy.

## Evidence

Two seeds agreed byte for byte, including the previous worker observation.
All 174 earlier programs matched. There were 38 adjacent advances,
40 same-rank refreshes, four growth steps and 360 member/rank witnesses.
The rotations exercise each feasible replacement count, not every subset.
1,044 proposals were within limits and 1,966 exceeded them. 1,396
invalid requests were refused. Each of 190 legal mixed splits checked
both owners and both input orders, giving 380 owner comparisons. Mixed
cases rechecked the unchanged picks with any growth filled. The old
base counter rejected the expanded witness at every endpoint pair.
Only four evidence fields changed across 5,605 catalog rows.

The worker receives an explicit assertion that the allowance was
retained. Buddy must compare both revisions before supplying that fact.
Incomplete earlier observations and changed sources cannot establish
a legal exchange. A proposal records no advancement, rest, or cast.

## Replay

Use the prior observation environment at RulesIngestion 6078850,
DungeonOverMind 4aac3458 and the registered SRD. Keep the predecessor
trace before switching the engine to aa55e1b. Retain full Git history
for the prior set reader. The candidate reader digests are in summary.json.
From the candidate RulesIngestion root use fresh output paths.

```sh
export OWTRACE="$OUT/optionWorker93" ORINDEX="$OUT/option-index.csv"
git show 6078850:evals/semantic_lifting/srd_effects/catalog.csv > "$ORINDEX"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_option_revisions.study "$OUT/retained$seed" || exit 1
  cmp "$OUT/retained$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_option_revisions/summary.json || exit 1
done
cmp "$OUT/retained17/observed.json" "$OUT/retained93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 17be61125c2421f41e938a6a and 727a8537090c1d9a9c5d3105.
