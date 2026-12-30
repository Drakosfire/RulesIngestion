# Starting training from independent sources

Gold already has the 18 typical ability links. The old constructor
uses English class rows and a separate axis map. Keep those as
comparators. The reviewed offers in this folder qualify each existing
entry table with a count, skill references and a digest of its row.
Only the comparison uses the earlier text reader. These are manual
Gold annotations. A new option still needs a reviewed relationship.

The fixed awards are already structured on all four background nodes.
Resolve either one direct field or one mechanics field. Refuse two.
The shared bonus rule limits contributions to one. Across the 5,032
class-choice and background combinations, 1,628 have an overlap.
Record both owners. This measures combinations, without deciding
whether any overlapping selection warrants replacement.

Two failures mattered. Two direct PDF anchors for skill proficiency
are outside the unit map. Reuse the source audit, confirm the subject,
edition, page and unique text before binding either. The progression
reader reserves all training_ predicates for saves. Keep skill offers
separate and leave the original table nodes untouched. Both prior
program digests and 174 existing action projections survived.

Fighter and Wizard are the development pair. Each other class was added
to that pair under the same compiler, using the complete background
set each time. All ten matched. We also rejected 51 damaged joins.
This proves the projection of core training only. No complete skill,
check, character, monster or execution status changes here. Later
entry, choices from other owners, Expertise and situational changes
must be verified independently.

## Reproduce

Use [the score inputs](../rank_scores/README.md#reproduce) plus CLAIMS
from [the locator audit](../source_locators/README.md), DungeonOverMind
444e0966 and the single catalog at RulesIngestion 262ba13. Run from
RulesIngestion with the same preflight environment and pdftotext.

```bash
export SKG="$OUT/scores93/projection.gold" SXPROGRAM="$OUT/scores93/program.json"
export SKI="$OUT/before-skills.csv"
git show 262ba13:evals/semantic_lifting/srd_effects/catalog.csv > "$SKI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_skills
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_skills.study "$OUT/skills$seed" || exit 1
  cmp "$OUT/skills$seed/summary.json" "$d/summary.json" || exit 1
done
for file in summary.json program.json projection.gold
do
  cmp "$OUT/skills17/$file" "$OUT/skills93/$file" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank_skills.py
```

Receipts 14df06e9887f7a14644fac5e and 6a3119a443ed864d1bbac9de
matched. Keep the host comparison separate.
