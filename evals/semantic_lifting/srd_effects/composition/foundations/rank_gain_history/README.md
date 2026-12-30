# Replay HP gains in advancement order

[Scope](plan.json) · [RulesEngine #126](https://github.com/Drakosfire/RulesEngine/pull/126) · [Results](summary.json) · [Single catalog](../../../catalog.csv)

SRD 5.2.1 page 23 places the gain before new features and gives
credit for modifier increases over the levels already attained.
The existing growth compiler verifies this basis. Recompiling the
joint Gold graph recovered both pinned programs and all 174 prior
action programs. No new rule table or compiler change was needed.
The previous worker refused the combined query at the first control.

A Wizard starts with Constitution 8 and 5 HP. Rolls of 1 at levels
two through four add one each after the minimum. Reaching 10 at
level four then credits four HP. The result is 12. Replaying every
roll using the final modifier produces 9 and loses the history of
those minimums. This case detects an error that ordinary fixed
progression can conceal.

Use a complete single-class score history with one observation for
each level after the first. Each is the fixed choice or a raw die
face. The new reply adds base HP, Hit Dice pools and one row per
gain with level, addition, modifier credit and running total.
Omitting observations retains the old reply. Neither result changes
recorded HP or current Combat state.

Fighter and Wizard ran first. The same worker and graph covered
the other ten classes. Across the 240 class and level pairs we
checked fixed, rolled and alternating sequences against an independent
calculation from the printed tables. Each reply without its growth
field matched the original. Two level-twenty changes and twelve
minimum cases were exercised. Twelve malformed or incomplete
requests were refused. Restart preserved the result. An unrelated
profile in the engine tests varies the die, credit and score axis.

At Constitution 3 the fixed option for Sorcerer and Wizard falls
below one. The printed minimum explicitly applies to rolled gains.
Return an unresolved base and retain the pools in these two probes.
Do not infer a floor. This measures base growth only. Other sources
of HP and interleaved class order remain open. Eight catalog links
changed. Reversing them recovers the exact previous catalog.
No whole definition was promoted.

## Reproduce

Use the [advancement setup](../rank_advance_worker/README.md#reproduce)
including AXHOST, AXPROGRAM and RCPROGRAM. Use DungeonOverMind
06f399ea and RulesEngine 2c6f398. Point HDHOST at a separate Buddy
checkout of 72164d262e52. Keep raw results in a fresh local OUT.

```bash
export HDI="$OUT/advance-504.csv" HDG="$OUT/advance93/projection.gold"
git show 72c96fc:evals/semantic_lifting/srd_effects/catalog.csv > "$HDI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_gain_history
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_gain_history.study "$OUT/gainHistory$seed" || exit 1
  cmp "$OUT/gainHistory$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/gainHistory17/observed.json" "$OUT/gainHistory93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 1d01347893cfd43d8197b833 and 14e5d0a14a0086e51586443f
agree. Replay df803719e7fdc361ccf323a0 reproduced the preceding
advancement observations byte for byte. The rank and catalog suite
passed 175 tests. The engine suite passed 141 tests.
