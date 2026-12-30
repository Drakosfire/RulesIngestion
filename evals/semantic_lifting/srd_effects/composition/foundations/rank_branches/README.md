# Which milestones apply?

[Goal](plan.json) · [Result](summary.json) · [Source comparison](../class_features/README.md)

A schedule knows when a choice is required. An actor record establishes
what was chosen. A heading may summarize several independent rules.
Keep these three facts separate. Counting each supporting record as a
new grant would turn 232 headings into 413 grants. Counting each heading
once would lose the 49 repeat occurrences in the 258 table entries.

The compiler joins the existing heading index, track rows and explicit
choice rule. Five rules had structured terms. The other seven use the
same reviewed single-choice, local-level relationship. This configuration
covers the single printed branch for each of twelve sources. It refuses
additional branches pending explicit support for their schedules.

## Evidence and limits

Seven distinct PDF locators occur on six supporting records. A raw unit
lookup failed on page 41 because the printed claim is inside a longer
unit. Check the unique hashed span against the pinned PDF first, then
check the pinned unit and its identity. [Offsets](locations.json) give
zero-based unit index, printed length and start within normalized text.
Page 62 has a line wrap and two copies of one reference. Both locators
survive. On page 46 a row span in the extracted table loses a printed
tier. The earlier Gold unit for that page independently matches the
complete printed digest. Keep that support and exclude the lossy unit.

Fighter and Wizard compiled in isolation. The same lowering matched
them again with the other ten. The printed headings, prior occurrence
audit and catalog agree on 240 rank coordinates, including 216 at which
the choice can be either observed or unresolved. The paired trace covers
25,080 ordered positive splits up to total 20. It tests local scheduling,
not legal multiclass entry. Six damaged joins failed. All prior progression
fields and 174 old action bodies matched. No new completed action.
This is retrospective transfer on known data. A scheduled heading alone
cannot authorize use, charge a resource or establish a subclass.

## Reproduce

Use the [previous comparison](../rank_changes/README.md#reproduce)
and the same physical evidence store, with DungeonOverMind 169472f4.
Run from RulesIngestion with its managed dependencies and preflight on
PYTHONPATH. Preserve private output locally. Final receipts were
e392f168a5ba616626b9e129 and da9a8ccccecade96c512708a.

```bash
git show 225c6fa:evals/semantic_lifting/srd_effects/catalog.csv > "$OUT/branch-index.csv"
export BINDEX="$OUT/branch-index.csv"
export CHG="$OUT/change93/projection.gold" CPROGRAM="$OUT/change93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_branches
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_branches.study "$OUT/branches$seed" || exit 1
  cmp "$OUT/branches$seed/summary.json" "$d/summary.json" || exit 1
done
for file in projection.gold program.json
do
  cmp "$OUT/branches17/$file" "$OUT/branches93/$file" || exit 1
done
```
