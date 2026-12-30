# Source qualification at discovery and payment

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/745)
and [Gold windows](../rank_eligibility/README.md) define the boundary.
Use the existing character binding release, progression program and
funding choices together. The host verifies ownership and supplies the
revision's ranks and observed origin. The worker qualifies the request
again before evaluating the same term for payment. Existing first-rank
selection checks and saved continuations remain separate.

For 240 single and 25,080 ordered pair inputs each checked twice, the
independent oracle expected 3,088 class matches, 25,320 origin matches
and 1,544 simultaneous matches. The worker agreed throughout. A mixed
rank input used four local ranks for healing and ten total ranks for
the proficiency lookup. A higher local rank or an absent origin blocked
an invalid submission. Fifteen bad cases failed. Older first-level
answers matched all eight control queries.

This tests rank and source admission using supplied observations.
It does not certify the legality of the full build. The six remaining
sources keep their previous first-level contracts. The two expanded
intervals still require live host validation.

## Reproduce

Continue from [the eligibility replay](../rank_eligibility/README.md#reproduce)
using DungeonOverMind 480bacfb, RulesEngine 25ae9ab and
the earlier detached Buddy host. Keep receipts and artifacts private.

```bash
export GWP="$OUT/grantWindow93/binding.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_eligibility_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_eligibility_worker.study "$OUT/eligibilityWorker$seed" || exit 1
  cmp "$OUT/eligibilityWorker$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/eligibilityWorker17/observed.json" "$OUT/eligibilityWorker93/observed.json"
```

Receipts 7d8132b19fa1b6ca487edf1f and f231917e833edfe7b560e599 agreed.
