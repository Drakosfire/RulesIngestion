# Ordinary spell choices by source

[Initial comparison](plan.json) · [Pinned repeat](grounded.json) · [Single catalog](../../../catalog.csv)

## Source boundary

The first build stopped at seven direct PDF anchors across six
spell definitions. Keep that failure. [Register the physical inputs](https://github.com/Drakosfire/DungeonOverMind/pull/704)
before repeating. For each anchor, search contiguous Stage B units
only on its original page. Four match the existing title separator
convention alone. Two require a line break to read as one space.
One requires both an internal separator and an apostrophe change.
A first attempt with just the apostrophe failed on page 158.
Accept exactly one span with the original SHA-256. Verify the saved
page, ordered unit identities and raw content hashes independently.
Preserve the original text and locator.

[The independent reader](source.py) uses the printed title coordinates,
class list columns and progression tables in SRD 5.2.1. It never supplies
the program. The 339 headers include 879 class claims. All 875 list
rows match Gold. The lists omit three claims for Phantasmal Force
and one for Mind Spike. Flaming Sphere has a different school in its
three lists. Check pages 132, 149 and 151 against the class tables.
Keep all seven disagreements visible. Ordinary eligibility cannot
establish access via an independent grant.

## Selection domains

[Result](summary.json) · [Graph join](link.py) · [Comparison](oracle.py)

Only 15 of the 74 printed table fragments had a class_list_for
relationship. Reuse the witnessed legends and the reverse split-table
continuation for the other 59. The original 211 first-level candidate
links stay in place. Some membership assertions run in the opposite
direction. Check both directions against the actual row and require
one owner. A difference in apostrophe shape is safe after a unique
identity match. A school disagreement is still a hold.

The compiler emits source groups and limits in the progression port.
A source reads its own slot columns or independent tier field.
Collection membership applies to the leveled book choices only.
A class list entry above the local ceiling stays outside ordinary
preparation even if another feature can grant it. A Ranger 4 and
Sorcerer 3 can pay at tier three but their local ceilings are one
and two. Four classes have no ordinary schedule.

The same compiled artifact covered the Sorcerer and Wizard controls
and the six other sources. This compares one fixed program across
the whole population. No blind or prospective holdout is claimed.
Each of eight sources was evaluated at 20 ranks against 339 options.
Of 54,240 comparisons, 36,660 were outside the class, 4,932 above
the local tier, 1,320 cantrips, 8,430 ordinary leveled choices and
2,758 leveled choices requiring the book. The seven unresolved pairs
accounted for 140 decisions. Eight adverse mutations were rejected.
All 174 action bodies were identical. No new executable spell credit.

## Reproduce

Use [the prior worker inputs](../rank_pool_worker/README.md) with
DungeonOverMind b4de0515 and the same saved STGB and SRD.
Keep the catalog at RulesIngestion b8e9a13 for SINDEX. The source
program, graph and summary matched byte for byte on both runs.
Gate receipts were 656d2e9d684805342e9029c0 and 59e680b0dbb501aacea68c7f.
Keep generated inputs and outputs private.

```bash
export PYTHONPATH="$PWD:$M/Research/preflight:$PYTHONPATH"
export SINDEX="$OUT/selection-index.csv"
git show b8e9a13:evals/semantic_lifting/srd_effects/catalog.csv > "$SINDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_selections
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m "${d//\//.}.study" "$OUT/sel$seed" || exit 1
  cmp "$OUT/sel$seed/summary.json" "$d/summary.json" || exit 1
done
```
