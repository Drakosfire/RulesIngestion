# Funding eligibility beyond first level

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/744)
follows [the payment results](../rank_funding_worker/README.md).
All five scalable accounts have correct prices. Only two grants have
a single complete direct activation with no independent spell choices.

Review the incoming uses of a source before expanding its eligibility.
At Fighter 2, Tactical Mind consumes the same account on a separate
check. It does not follow a healing activation. At Fighter 5, Tactical
Shift adds a movement choice to the activation. The two incoming links
already distinguish the events. We recorded those two interpretations
in roles.json and attached witnessed activation_dependency edges.
The compiler sees a shared account or an activation consequence and
a local milestone. No action key selects behavior. Unknown consumers
and contradictory roles prevent compilation.

The resulting class interval starts at one and ends before five.
The origin case transfers without a new edge. It uses the independent
species definition and direct benefit relationship. A name alone
cannot create a grant. The existing binding manifest carries the new
windows and Gold revision. First-level selections and the ranked
funding file are unchanged. Keep six other sources at first level.
This is a conservative release boundary. A missed incoming link in
the original source still requires editorial review.

## Reproduce

Follow [the payment worker run](../rank_funding_worker/README.md#reproduce)
with DungeonOverMind 76846259 and RulesEngine 063427e.
Keep the generated bundles, evidence and receipts private.

```bash
export GWBASE="$OUT/fundingWorker93/bundle" GWI="$OUT/prior-eligibility.csv"
git show 948a441:evals/semantic_lifting/srd_effects/catalog.csv > "$GWI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_eligibility
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_eligibility.study "$OUT/grantWindow$seed" || exit 1
  cmp "$OUT/grantWindow$seed/summary.json" "$d/summary.json" || exit 1
done
for file in binding.json projection.gold
do
  cmp "$OUT/grantWindow17/$file" "$OUT/grantWindow93/$file" || exit 1
done
```

Receipts c065026cb387b560929e9bac and 15f0379c6575dbd858d9eb5d
agreed. Fourteen damaged joins failed. All 174 prior programs retained
their original bodies. No live admission from compilation alone.
