# Changing an ordinary prepared list

[Registered comparison](plan.json) · [Measured counts](summary.json) · [Catalog](../../../catalog.csv)

The eight individual change clauses agree with the eight summary
rows on SRD 5.2.1 page 104. The summary is a useful independent
read of the table, but “gain a level” loses which class must advance.
Use the local trigger in the individual clause. The summary supplies
the unlimited replacement count for the book case alongside the
source rule requiring a book and preserving the count. Joining by
name alone would conflate a change of list with a new slot or a
change in cantrips. Require both witnesses and preserve their IDs.

| Source | Ordinary leveled replacements |
| --- | --- |
| Bard, Sorcerer, Warlock | Up to one on a level in this class |
| Paladin, Ranger | Up to one on finishing a Long Rest |
| Cleric, Druid, Wizard | Any on finishing a Long Rest, subject to the source pool |

Count old choices removed, excluding additions from growth. Never
use the combined slot tier. There are 160 distinct rest windows
and 152 adjacent local advances. The two control policies compiled
alone, then the same function handled six more sources. This is
retrospective transfer across known evidence. It does not measure
blind discovery. All 54,240 option decisions and 174 existing
action bodies were preserved. Five broken joins were rejected.
The opaque source tests also reject conflicting numbers, clocks,
invalid flags and unhandled restrictions. No new complete actions.

These are ordinary policy windows. They do not by themselves
validate a roster or prove a rest, ownership, acquisition history,
a higher-level exception such as Magical Secrets, or a legal
character. Keep external grants separate. No live replacement,
book edit or resource mutation was tested here.

## Reproduce

Use the [source comparison](../rank_selections/README.md#reproduce)
with DungeonOverMind 423113ff and the same SINDEX and SRD.
Run in the project environment from RulesIngestion. The final
receipts are 0be0d7c89f2a9c328eb6ca08 and 878fbfa8923d0cf5f1fe0a95.
The initial 2adca892f17543b62db94850 yielded the same files before
strict rejection of extra mechanical fields. Keep raw outputs local.

```bash
export SGOLD="$OUT/sel17/projection.gold" SPROGRAM="$OUT/sel17/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_changes
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_changes.study "$OUT/change$seed" || exit 1
  cmp "$OUT/change$seed/summary.json" "$d/summary.json" || exit 1
done
for file in projection.gold program.json windows.json
do
  cmp "$OUT/change17/$file" "$OUT/change93/$file" || exit 1
done
```
