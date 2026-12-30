# Class saving throw training

[Question](plan.json) · [Receipt](summary.json) · [Starting order](../rank_observations/README.md)

The level-one builder could read a starting row, and progression had
both entry links. Applying the starting row for each class would give
a Fighter who later took Wizard two extra saves. The later entry rules
grant none. Check each joining paragraph separately. Print layout
splits the heading, so the printed reference normalizes line breaks
and checks both the class and the joining paragraph before pairing.

Keep the first class as an observation. Use its training row once.
The two later grants with typed save proficiency fields have their own
feature witnesses. Use their local ranks. A Wizard 1 then Rogue 15
with Wisdom 14 has +7, with two sources. The reverse initial choice
also gives +7 on that save, from one source, and changes Dexterity.
Disciplined Survivor grants all axes at Monk 14. Its optional reroll
is separate and stays unexecuted. Reject unknown conditions and
ambiguous scopes rather than promoting them to passive benefits.

The graph links 52 dependencies in the single catalog. Fighter and
Wizard exercised the same compiler before the other ten tracks.
Compare all 240 ranks, 25,080 ordered splits and 360 score rotations
against the printed reference. Among those checks 1,148 individual
save values have overlapping contributions. Count the shared bonus
once. Nine corrupted relationships failed. All prior progression fields
and the original 174 action bodies matched. This checks the compiled
terms and supplies the expected replay. No actor write, conditional
effect, final save, or newly completed action follows from this proof.

## Reproduce

Start with the [growth artifacts](../rank_growth/README.md#reproduce)
and preflight at DungeonOverMind badef3c0. Keep source material and
generated outputs private. Use an empty output directory for each run.

```bash
export HPG="$OUT/growth93/projection.gold" HPPROGRAM="$OUT/growth93/program.json"
git show 1a5c72d:evals/semantic_lifting/srd_effects/catalog.csv > "$OUT/training-start.csv"
export SVI="$OUT/training-start.csv"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_training
for seed in 37 73
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_training.study "$OUT/training$seed" || exit 1
  cmp "$OUT/training$seed/summary.json" "$d/summary.json" || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/training37/$f" "$OUT/training73/$f" || exit 1
done
```

Receipts ee4e6db81bf4d700e63af8a4 and 7775e434ef1e05b763ec4eba matched.
