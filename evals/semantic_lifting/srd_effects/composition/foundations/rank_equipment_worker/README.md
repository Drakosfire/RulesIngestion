# Positive training across class order and selections

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/816) · [RulesEngine](https://github.com/Drakosfire/RulesEngine/pull/138) · [Source comparison](../rank_equipment_training/README.md)

Use the same earned decision and rank validation as the feature menu.
First and later entry are distinct sources. List order carries no
meaning. An unknown first class in a mixed build withholds both roles
while a recorded eligible option still contributes. If an option changes,
drop only its own grants. For example, a starting Fighter keeps heavy
armor training when a Cleric selection changes away from Protector.
A starting Cleric with a later Fighter level may depend on that choice.

## Results

Use the printed reference for membership and the reviewed item labels
and source keys for alignment. Check Fighter and Cleric first, then keep
the same worker through the remaining tracks and Warden. The two runs
matched for all 240 class levels and 25,080 ordered two-class rank
splits up to total level 20, putting the first class last on the wire.
These are rank combinations independent of score eligibility.

For Cleric and Druid, compare every pair of selections or omissions
at each of 190 rank splits. Both starting orders gave 3,420 cases and
unknown order another 1,710. Check each active source and each item's
set of contributors. Across all successful checks including controls
and restart, 151,277 item observations had multiple contributors. They
count once per item per check. No numeric bonuses are added here.
The synthetic crew test also checks the removal of an overlapping grant.

Fourteen negative controls cover missing and changed artifacts, wrong
tracks, invalid ranks, stale branches, duplicate and foreign choices,
and extra fields. The earlier host replay and all 174 action programs
matched. The single catalog adds evidence on 93 of 5,605 rows. Zero new
fully executable items. Training alone establishes neither possession,
equipped state, mastery, attack totals nor the effects of wearing armor.

## Reproduce

Complete [the printed comparison](../rank_equipment_training/README.md#reproduce)
at 86a2deb. Preserve inputs, earlier receipts and Git object history.
Use RulesEngine 819731e and DungeonOverMind 75407896 with this revision.

```bash
export GTPROGRAM="$OUT/gearTrain93/program.json" GTGRAPH="$OUT/gearTrain93/projection.gold"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_equipment_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_equipment_worker.study "$OUT/kitWorker$seed" || exit 1
  cmp "$OUT/kitWorker$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts b43973712f41d7b8e132ee13 and cee53aff8e87cb4d870d24d1.
