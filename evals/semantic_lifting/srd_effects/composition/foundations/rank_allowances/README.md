# Limits from class tables

[Plan](plan.json) · [Replay](summary.json) · [Single catalog](../../../catalog.csv)

The installed account reader has a fixed limit and first-level eligibility.
The rank reader already has all 2,720 progression cells. A heading is
insufficient evidence that a column pays for an action. Use the feature
owner, award rank, supporting rule and the column it designates together.
Store a reference to the existing column. Each result is keyed by its
source, even when another class uses the same label.

Second Wind and Rage matched the two installed first-level limits. The
same compiler took six more graph relationships for Cleric, Druid, Monk,
Paladin, Ranger and Sorcerer. Gold uses different field names, including
a nested field for the free casting allowance. The Cleric rule names its
table directly without an outgoing table link. The Rage rule has a
milestone and no separate class_level attribute. Require both witnesses
to agree whenever both exist. Six printed dashes precede acquisition.
Treat them as unavailable. The 272 ordered splits with both Channel
Divinity sources retain both limits.

The eight columns cover rank-indexed class account sizes only. Exclude
die sizes, passive bonuses, selection limits, spell slots and quantities
derived from a score or an expression. A current balance still requires
a receipt or an observation. Changes to payment, recovery, conditional
riders and authorization need independent verification. This proof
changes no action status and includes no new live permission.

## Reproduce

Start with [the training graph](../rank_training/README.md#reproduce).
Use DungeonOverMind 9b0370f4 and a Buddy checkout at 1c4aebd1cfc4.
Keep the PDF, generated files and receipts private.

```bash
export RCG="$OUT/training73/projection.gold" SVPROGRAM="$OUT/training73/program.json"
export RCF="$U/apps/live_control_server/services/attack_bundle/funding.json"
export RCI="$OUT/allowances-start.csv"
git show 7118b6f:evals/semantic_lifting/srd_effects/catalog.csv > "$RCI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_allowances
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_allowances.study "$OUT/allowances$seed" || exit 1
  cmp "$OUT/allowances$seed/summary.json" "$d/summary.json" || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/allowances17/$f" "$OUT/allowances93/$f" || exit 1
done
```

Receipts 38bb517724d9af285591b4e9 and edbe486aa44964b084f16905 matched.
All 174 prior programs retained their bodies. Eight damaged bindings
failed. No new inference or automatic ingestion.
