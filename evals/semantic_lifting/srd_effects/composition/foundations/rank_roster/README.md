# Ordinary spell lists at a recorded class level

The same Gold selection domains and limits can check a complete
current observation. The change comparison needed a prior set after
level one. Inventing an earlier list or a rest to pass that comparison
would introduce false history. RulesEngine #132 shares the leveled
set check and the cantrip limit with the existing menu. Each source
stands alone. A book witness is positive evidence for selected members
only. A list cannot establish acquisition, a legal transition, an
automatic grant, a slot or permission to cast.

## Results

Wizard and Sorcerer ran first, then six other sources on the same
reader. No Gold, compiler or Buddy adapter changes. All 160 class
ranks matched the printed comparison. Of 54,240 coordinates, 1,320
were cantrip choices and 11,188 were eligible leveled choices,
including 2,758 requiring collection evidence. Each eligible
coordinate appeared inside a complete list. We checked 10,223
complete sets by replacing one member at a time. This covers the
domain, not every combination. The comparison also exercised each
of 43,052 exclusions from the leveled set, including cantrips.
There were 44,423 rejections overall. All 152 mixed probes agreed in
both orders and 131 rejected a higher-tier substitution.

The printed disagreement remains visible. Flaming Sphere has three
conflicting classifications. Phantasmal Force lacks three list rows.
Mind Spike lacks its Sorcerer row. The first two have no agreed
ordinary source. Fail those seven pairs closed. Existing grants and
printed sheets remain separate. The catalog marks all 339 definitions
as checked for membership and eight limits as checked for complete
sets. No spell gained execution credit.

The earlier change trace matched, including 6,315 allowed and 3,945
over-limit comparisons. All 174 action bodies matched. An altered
program failed startup. The unrelated fixture initially omitted a
configured source and correctly failed admission. Once complete, it
proved independent tier and collection rules. All 147 Rust tests passed.

## Reproduce

Use [the joining replay setup](../rank_joining_worker/README.md#reproduce)
and [change host inputs](../rank_change_worker/README.md#reproduce)
including CHHOST at Buddy b78b9b1d8a38. Keep the progression program,
Gold artifacts and earlier pins. Use DungeonOverMind ca047b01 and
RulesEngine cd1b5d1. From RulesIngestion with OUT set to scratch space

```bash
export LRHOST="$JHOST" LRI="$OUT/earned-training-index.csv"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_roster
git show 857505c:evals/semantic_lifting/srd_effects/catalog.csv > "$LRI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_roster.study "$OUT/roster$seed" || exit 1
  cmp "$OUT/roster$seed/summary.json" "$d/summary.json" || exit 1
done
```

Receipts f61d2f697921b79d1ff0f0c9 and 466d37ab6b7370da3ce47a35
matched on measurements and trace. No provider or live sheet writes.
