# Replay class contributions on the installed worker

[Plan](plan.json) · [Receipt](summary.json) · [Source comparison](../rank_training/README.md)

The same host transport used for growth accepts the observed first
track and available scores. Prior bundles reject the new query.
Use source identity for evidence and owner for display. The shared
bonus applies once when the set is nonempty. Unknown starting order
holds the result. A missing score withholds only that value and keeps
its sources. Invalid supplied scores fail the request.

Two seeded replays matched the independent comparison at every one of
240 ranks, 25,080 ordered splits and 360 score rotations, including
1,148 overlaps. The comparison trace covers owners and values. A
separate trace checks exact source identity across repeats. Nine
invalid queries failed. Both holds, restart, altered file refusal and
earlier traces through option discovery passed. This establishes
class contributions only. It grants no reroll and does not override
sheet values, auras or other situational modifiers.

## Reproduce

Use [the previous host and inputs](../rank_observations/README.md#reproduce),
[the training inputs](../rank_training/README.md#reproduce),
DungeonOverMind d3f053fb and RulesEngine cd6836b. Keep outputs private.

```bash
export SVPROGRAM="$OUT/training73/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_training_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/trainingReplay$seed" || exit 1
  cmp "$OUT/trainingReplay$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/trainingReplay17/observed.json" "$OUT/trainingReplay93/observed.json"
```

Receipts dd76317467307c946d0795f6 and 2e24249fa276949a388eedbd.

## Catalog

Set `SRD_TRAINING_GOLD="$OUT/training73/projection.gold"` in the
existing catalog build. To isolate this step, load the frozen
training-start.csv with catalog.read, apply catalog.rank_training
and compare catalog.encode against the maintained catalog at this
revision. Removing just the fourteen links must reproduce the seed
bytes. The 36 track, trait and joining records and two shared rules
already have links. Keep those intact. The six axes, six remaining
basis rules and two passive features gain links. No status changes.
