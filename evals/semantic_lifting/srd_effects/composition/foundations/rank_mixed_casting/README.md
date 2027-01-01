# Mixed-class spell qualification and payment

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/880) ·
[Prior account replay](../rank_account_worker/README.md) ·
[Measured counts](summary.json) · [Single catalog](../../../catalog.csv)

The installed rank reader can answer the class question. Buddy still
asks the older permission reader about mixed ordinary spells. That route
checks one combination of two classes and one printed slot schedule.
It cannot express distinct balances at the same level.

## What the comparison measures

Use all 12 choices for the first class and 11 for the second. There are
190 positive rank splits with total at most 20 for each ordered pair.
Test every applicable owner among the eight spell sources against all
45 installed actions. This gives 25,080 ordered pairs and 1,504,800
owner and spell observations. Reversed orders are separate checks.
Each is an isolated probe with positive selection, collection and
synthetic ability evidence. These counts do not measure legal complete
characters, actual prepared lists or successful casts.

For each owner compare membership with the single-class menu at the
owner's own level, then verify its casting profile, total proficiency
and combined accounts. Independently submit the older permission
request with the shared schedule when present, otherwise the separate
schedule. Do not invent a schedule for an unresolved combination.
Compare supported tiers as potential payers only. Current balances,
costs, player choices, slot expenditure and effects remain untested here.

| Observation | Count |
| --- | ---: |
| Qualified by source | 353,716 |
| Outside the eligible menu | 1,151,084 |
| Older permission qualified and in menu | 710 |
| Older permission qualified and outside menu | 104 |
| Qualified by source but older permission held | 352,168 |
| Qualified by source but combined schedule unresolved | 838 |
| Both accounts have a compatible tier | 22,888 |
| Both can pay at the same tier | 12,708 |

The last two rows overlap the preceding counts. Of 9,900 observations
without a schedule, 838 were otherwise eligible. Keep the unresolved
rounding for the two half progressions visible. The control Bard 5 and
Fighter 1 qualified for Healing Word in both orders with counts 4, 3, 2.

Five spells account for the 104 positive permissions outside the local
menu. Lesser Restoration and Shatter each contributed 8, Mass Healing
Word 16, Mass Cure Wounds 32 and True Seeing 40. Further supported-slot
checks can still refuse them. This comparison does not show an illegal
cast, a balance change or a production incident.

## Decision

Use the installed membership decision for class spells when binding
accepted mixed sheets. Preserve local rank, the printed occurrence and
source, preparation or book evidence, total proficiency and the correct
ability. Keep the older accepted controls under regression tests.
Do not infer permission from capacity or grant exceptions to individual
spells. Keep origin grants and ambiguous readings separate.

Gold already separates multi_preparation, multi_spell_ability,
multi_higher_slots and multi_pact_slots. The latter records both
directions of compatible spending. A single numeric tier is ambiguous
for 30 installed actions. Carry the payment account alongside the tier
before admitting overlapping balances. Verify both directions, retry,
Undo and independent rest events at the host boundary. No change to
the graph, compiler, worker, host or completed coverage in this study.

## Reproduce

Start with the [account worker environment](../rank_account_worker/README.md)
and preserve its replay outputs and earlier frozen host extracts. Use
DungeonOverMind 2c794b4a and RulesEngine c9bcc622. Set BUDDY to the
Buddy repository. From RulesIngestion, in an isolated output directory
on Projects, run

```sh
export MXT="$OUT/accountWorker93" MXI="$OUT/account-worker-index.csv"
export MXHOST="$OUT/mixed-casting-10493"
git show 41cc8b9:evals/semantic_lifting/srd_effects/catalog.csv > "$MXI"
mkdir "$MXHOST"
q=apps/live_control_server/services
git -C "$BUDDY" archive f4efb8738502 "$q/attack_bundle" "$q/combat_cast.py" "$q/paid_slots.py" "$q/class_occurrence.py" "$q/rank_account.py" "$q/attack_worker.py" apps/live-control-ui/src/combat/SlotChoice.tsx tests/test_cast_permissions.py | tar -x -C "$MXHOST"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_mixed_casting.study "$OUT/mixed$seed" || exit 1
  cmp "$OUT/mixed$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_mixed_casting/summary.json || exit 1
done
cmp "$OUT/mixed17/observed.json" "$OUT/mixed93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts f19dcd97839a493f56845fe8 and c5119e6f8db63912314d848f
agreed byte for byte on observations and summaries. Both reproduced
the prior account trace, capacity checks and 174 earlier programs.
