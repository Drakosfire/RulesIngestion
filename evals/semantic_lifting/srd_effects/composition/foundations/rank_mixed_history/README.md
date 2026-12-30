# Use the scores and gain source earned at each level

[Goal](plan.json) · [Registered comparison](https://github.com/Drakosfire/DungeonOverMind/pull/772) · [Score replay](https://github.com/Drakosfire/RulesEngine/pull/129) · [Growth](https://github.com/Drakosfire/RulesEngine/pull/130) · [Evidence](summary.json) · [Catalog](../../../catalog.csv)

## The counterexample

A Wizard begins with STR 12, DEX 8, INT 15 and CON 17. At Wizard 4
choose one point each of Strength and Constitution. If Fighter 1
comes next, STR 13 meets the entry requirement. If Fighter 1 came
at character level two the same starting values missed it. Returning
to Wizard and making the same choice later gives the same final
scores, yet leaves the earlier comparison unchanged. A reported
history can have a shortfall. It must remain reviewable.

Both characters earn four d6 and one d10. A fixed gain at level two
comes from different classes. Pool totals cannot identify the die
to validate a roll. Select the local source before applying the old
modifier and any rolled floor, then apply a positive change over all
attained levels. Only the first level uses the initial award. Retain
the prior hold if a fixed gain falls below the supported minimum.

## What changed

[Mixed awards](../rank_mixed_awards/README.md) already map local ranks
to earned levels. Share that verified schedule with score history.
Carry a starting assignment, ordered allocations and the same path
as the elections request. Validate each choice and cap before storing
its result. Once all choices resolve, compare the last earned values
strictly before each new class using the [existing entry check](../rank_acquisition/README.md).
Report entry outcomes independently of any reported observations.
No mixed verdict while a choice remains unresolved. Optional gains
are ordered by total level beginning at two. The same evaluator
supports non-SRD axes, units, floors and die sizes.

## Evidence and limits

After the two Wizard and Fighter controls, freeze the profiles, engine
and host. The independent fixture reads class requirements and growth
values from the printed tables. It compares complete replies for
25,080 ordered rank splits in consecutive blocks, 132 alternating
orders to level 20 and 1,320 ordered triples with a return. One
selection policy exercises repeatable split increases, a capped Boon
and distinct style choices. Every new class checks all held classes.

The 26,534 mixed histories include 6,703 satisfied and 21,151 failed
entry comparisons, 76,100 changes, 339,116 gains and 41,494 nonzero
credits. The fixture deliberately reuses one assignment. Those counts
measure comparisons, not legal builds or a population success rate.
Ten malformed cases were refused. The previous 240 single-track
positions retained their entire gain trace. All 174 action bodies
matched the earlier baseline. No new whole feature was demonstrated.
Only 48 evidence links changed. Training, replacements, conflicting
observations, temporary modifiers, other HP sources and qualification
to advance remain separate. Never derive current HP from this trace.

## Reproduce

Follow [the mixed award setup](../rank_mixed_awards/README.md#reproduce)
with DungeonOverMind 0909e44a, RulesEngine 1126f72 and Buddy 65c43f3aebac.
Keep the earlier input pins. Use a fresh private output directory.

```bash
export MYHOST="$MXHOST" MYI="$OUT/mixed-award-index.csv"
git show b1fad7d:evals/semantic_lifting/srd_effects/catalog.csv > "$MYI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_mixed_history
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_mixed_history.study "$OUT/mixhist$seed" || exit 1
  cmp "$OUT/mixhist$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/mixhist17/observed.json" "$OUT/mixhist93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Both seeds produced the same bytes. Receipts 8f91d62fe21c145f3a1d114d
and ed65f84e1ff163df1ebb5faf. Rust passed 145 tests. Rank and catalog
checks passed 176.
