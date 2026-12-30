# Recover local levels from observed order

[Goal](plan.json) · [RulesEngine #127](https://github.com/Drakosfire/RulesEngine/pull/127) · [Measured replay](summary.json) · [Catalog](../../../catalog.csv)

A Fighter taking Wizard and returning to Fighter has local ranks
one, one and two. Taking both Fighter levels first has local ranks
one, two and one. Both end at Fighter 2 and Wizard 1 with the same
starting class. One needs the entry check at level two, the other
at level three. Sorting the final sheet loses this information.

[Rank coordinates](../rank_axes/README.md) already separate local
feature rank from aggregate proficiency. [Entry](../rank_entry_worker/README.md)
already checks all held tracks plus the new one. The joint Gold
compiler checks both policies. A new query composes them over the
supplied order. No further relationship, compiler edit, registration
per class or guessed order was needed. The existing prospective
check remains usable independently.

Provide the final ranks, total and a path containing the order and
observations. Index each observation by the total level about to
be gained. Each first entry after the starting track evaluates
only the scores for that point. An unknown result stays unknown.
A failed result explains the requirement. The remaining coordinates
describe what was reported. They do not authorize advancement.
Returning to a held track has no new entry check. Historical facts
at the start, a return or a nonexistent entry are rejected. The
reported order must reproduce the entire final multiset.

## What transferred

The two controls ran first in both orders. The same release served
the other ten classes. Printed class tables and aggregate bonuses
supplied independent expectations. The replay exercised all 240
single-track ranks, all 25,080 ordered two-track splits in blocks
and the same splits alternating until one track ran out. These
are two sampling strategies. They overlap, especially at level two.
They do not exhaust all interleavings.

The test also checked all 132 ordered pairs with missing scores and
4,224 comparisons from 32 threshold masks per pair. Some masks
coincide after irrelevant fields are removed. For each of 1,320
ordered triples the first entry passed, a held track was advanced,
then the next entry failed with new observations. The check included
all then-held tracks. Fourteen malformed requests failed closed.
The Rust tests also use negative thresholds, opaque names and
three levels. An absent entry policy cannot approve a path.

All 174 existing action programs survived recompilation. Reversing
the 56 new evidence links restores the previous catalog exactly.
No complete character, feature or action was added. Mixed-class
award timing, automatic score changes, spell selection and HP
composition still need to consume these coordinates.

## Reproduce

Follow the [gain setup](../rank_gain_history/README.md#reproduce)
with DungeonOverMind beca41dc and RulesEngine c149573. Point ORHOST
at Buddy efd18552420b. Keep the previous host pins and all local
artifacts. Run from RulesIngestion with the same Python path.

```bash
export ORI="$OUT/gains-506.csv"
git show 9b105b4:evals/semantic_lifting/srd_effects/catalog.csv > "$ORI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_acquisition
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_acquisition.study "$OUT/acquisition$seed" || exit 1
  cmp "$OUT/acquisition$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/acquisition17/observed.json" "$OUT/acquisition93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 7b18d4be62d9c502f53f96b8 and 29bf1f6c093076917016fc93
match. The earlier gain study at seed 17 produced receipt
62721bfced2f3830375efbf2 with identical observations to the
prior worker. The rank and catalog suite passed 175 tests and
the engine passed 142 tests.
