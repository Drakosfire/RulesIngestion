## Equipment requirements

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/885) ·
[Earlier population](../definitions/README.md) · [Single catalog](../../../catalog.csv)

### Goal

For every magic item heading, decide what evidence establishes a need
for attunement. Separate an unrestricted prerequisite, a restricted one,
no such requirement and unresolved evidence. Keep independent item
instances separate from definitions. A reference to the general rule
does not establish that the item requires a bond or that a character
has one.

1. Compare every printed heading with the current joined Gold witness,
   including the ten already catalogued under another kind. Compare
   direct references to the general rule with the printed result.
2. Use the Amulet of Health, Staff of Healing and Bag of Holding to
   test required, restricted and absent cases. Freeze the reader. Run
   the rest without any item-specific branch. Report every exception.
3. Add supported requirements as evidence-backed graph relationships.
   Keep variant-specific grants and prerequisites that need more facts
   held. Reopen the exact graph and check all earlier program bodies.
4. Reconcile the single catalog. No item earns a live execution credit
   from a definition check. Carry the resulting restrictions to generic
   actor eligibility and instance ownership before projecting benefits.

## Findings

All 258 printed item headings matched their individual catalog witnesses.
Use `source_family` to identify them. Filtering on row kind alone loses
ten definitions already represented as actions. The 140 existing
direct references to the attunement rule predict the positive set exactly
in this release. Of those, 119 require a bond without naming an actor
restriction in the subtitle and 21 also name a qualifier. The remaining
118 have no requirement in the heading. The historical metric
`unrestricted` counts this last group only. Check variants and body text
before deciding anything about use.

The graph gains an `item_requirement_evidence` relationship per heading
with the source, location digest, basis, state and printed qualifier.
Only 256 are direct. The Lantern of Revealing has a PDF locator and a
unique matching heading on the same page. Spell Scroll has a table
owner with a reciprocal connection to a separate header. Neither
exception transfers body evidence or grants use. The compiler, worker
and Buddy stayed frozen. All 174 prior programs, the directed payment
program and 1,292 ownership rows survived. No new executable items.
The catalog change is confined to related capability annotations.

Separate three questions when continuing this work. What does this
definition require? Does this actor meet the prerequisites? Is this
particular instance attuned to that actor at the encounter time?
Possession proves neither eligibility nor an active bond. A qualifier
string is evidence for review. It cannot be interpreted during play.

## What failed

* Receipt c9326395685e1dfa46a354c7 measured 233 of 255 non-controls
  on the first freeze. Italic body lines, repeated rarity annotations
  and missing direct citations left 22 unresolved. See [first pass](initial.json).
* dd30fa77afdd25590645442a separated paragraphs by baseline, retained
  balanced parentheses and checked the independent same-page header.
  [One unresolved table owner](columns.json) remained. Requiring a
  reciprocal connection and a unique header-only unit resolved it in
  8fffad31b90f8373e0963f79 and f835a425fbbec47594adfff4.
* The release comparison (8aa7f7552ea6ae1b9bcf4822 and
  b344a12b05414ca3c79a5999) exported the restricted set. Review found
  a prefix could lose a wrapped restriction. Comparing both complete
  fields preserved every edge. All 255 non-controls reconciled after
  these revisions. The revisions used observed failures,
  so only the first pass measures initial transfer.

## Replay

Use [the preceding setup](../rank_payment_worker/README.md) and its
payments93 output. Use DungeonOverMind 0677d5e0 for this registration.
Keep the same pinned SRD PDF, environment and research paths. From
RulesIngestion with a fresh output root on Projects run

```sh
export ATG="$OUT/payments93/projection.gold" ATCTRL="$OUT/payments93/program.json"
export ATINDEX="$OUT/equipment-rank-index.csv"
git show bf32778:evals/semantic_lifting/srd_effects/catalog.csv > "$ATINDEX"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_attunement.study "$OUT/requirements$seed" || exit 1
  cmp "$OUT/requirements$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_attunement/summary.json || exit 1
done
for file in projection.gold relations.json gaps.json
do
  cmp "$OUT/requirements17/$file" "$OUT/requirements93/$file" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 567beab12a3cd8f43b7b3e2c and 83c74d29b70a09320302184f yielded
identical [results](summary.json), graphs, edges and empty gap sets.
Each control rejected altered coordinates, an altered title and missing
support. Public tests also cover clipped qualifiers, ambiguous headers,
wrong pages, changed sources and missing reciprocal links.
