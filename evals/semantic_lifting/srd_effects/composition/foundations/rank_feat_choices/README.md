# Where a character can select a feat

Use the [single catalog](../../../catalog.csv) and [previous worker](../rank_grant_worker/README.md).
Training already accepts a reported elective. It cannot justify
that election. Ask first which award the character earned, then
which selections fit the award and what they already held at that
point. Resolve benefits independently.

All 17 roots carry definition witnesses. Selecting IDs by prefix
misses seven Boons and Magic Initiate. The reviewed category edges
cover four Origin, two General, four Fighting Style and seven Epic
Boon definitions. A recommendation establishes no selection.
Match each prerequisite feature to its rank anchors. A similarly
named resource or spell list never grants a feature. For example,
Pact Magic alone cannot satisfy an explicit Spellcasting requirement.
Grappler requires one of two scores at acquisition. A later score
cannot establish an earlier qualification.

| Source | Gold records | Award occurrences |
| --- | ---: | ---: |
| Fixed background | 4 | 4 |
| Species choice | 1 | 1 |
| Ability Score Improvement | 12 | 51 |
| Epic Boon | 12 | 12 |
| Fighting Style including Champion | 4 | 4 |
| Total | 33 | 72 |

These counts describe the population, not one character. Both
advancement headings allow other qualifying feats. Paladin and
Ranger have alternatives outside the feat set. Champion adds a
separate award. Preserve both when the character has two styles.
Fighter replacement needs separate timing and evidence of the
previous selection. Sage carries an explicit entitlement. Acolyte
supplies a name and a link. Both select the same Magic Initiate
root with different lists. Repetition uses the remaining lists.

Keep four exceptional sources pending. Lessons of the First Ones
requires the invocation choice and distinct prior selections from
that source. The level-20 option requires GM approval and excess XP.
Wish requires replacement dependency checks. A custom background
requires its creation decision. Category, prerequisite and repetition
membership by themselves prove neither an award nor a benefit.

## Evidence

The annotation supplies reviewed role membership and source semantics.
The compiler reads typed levels, score dimensions, prerequisite anchors,
variants and milestone occurrences. The transfer exercise keeps Fighter
and Wizard so both feature prerequisites have witnesses. It adds ten
other tracks individually, then nine remaining candidate definitions to
the fixed origin and style controls. These are subset comparisons with
known expected answers. The same input graph supplied the complete
reference. They do not establish discovery on unseen books.

All 54 mutated relationship payloads were rejected. A crew fixture
checks two unrelated score dimensions, a variant and a repeated award.
The 174 older action projections, skill awards and rank programs survived.
The comparison identifies 64 catalog witnesses for the evaluator replay.
No reachability, execution or live count changes in this step.

## Reproduce

Start from [the prior replay](../rank_grant_worker/README.md#reproduce).
Use DungeonOverMind a9c5d460 and the catalog at RulesIngestion c296b32.
Keep Gold and generated programs local. In the registered environment
with the preflight module and equipment dependencies on PYTHONPATH run

```bash
export FTG="$OUT/grantChoices93/projection.gold" FTI="$OUT/grants-495.csv"
git show c296b32:evals/semantic_lifting/srd_effects/catalog.csv > "$FTI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_feat_choices
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_feat_choices.study "$OUT/featChoices$seed" || exit 1
  cmp "$OUT/featChoices$seed/summary.json" "$d/summary.json" || exit 1
done
for f in program.json projection.gold
do
  cmp "$OUT/featChoices17/$f" "$OUT/featChoices93/$f" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts de733cd560cc91578a1af753 and 77355d45e201c8e1617efd64 matched.
