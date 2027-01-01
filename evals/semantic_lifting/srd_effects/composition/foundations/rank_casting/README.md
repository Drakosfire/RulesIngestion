# Base spell values by class

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/873) ·
[Existing class binding](../binding/README.md) ·
[Prior comparison](../rank_option_revisions/README.md) ·
[Single catalog](../../../catalog.csv)

A Cleric 3 / Wizard 2 with Wisdom 16 and Intelligence 12 has a total
proficiency bonus of +3. The Cleric base attack is +6 and the save DC
is 14. The Wizard values are +4 and 12. A spell on both lists still
needs its actual source. These are base values before any situational
effects, equipment or printed exceptions. They grant no spell or cast.

## What worked

Read the relationships already published in the ranked Gold projection.
The older level-one Wizard example has an initial-level edge on the DC
rule. Following that edge at level five would preserve +2 incorrectly.
Instead join both formula roles to the witnessed total-rank basis.
The class feature selects the ability. The modifier table already used
for HP supplies the numeric mapping independently of that ability.
Use the common progression digest. The port carries each source axis
and the separate offsets, without copying any progression tables.

Cleric and Wizard supplied the development pair. The same reader on
the same graph handled the other six ordinary sources. No individual
spell registrations or additional graph edits were needed. The print
comparison covered the two formula presentations on pages 23 and
106, the class rule on page 25 and the eight class passages. Warlock
uses a different article, which belongs only in the independent source
check. The runtime requires no prose.

Both seeds matched across 4,800 single-source level and score checks,
240 single ranks and 25,080 ordered pairs. The pairs use three distinct
scores to expose ownership errors. They do not exhaust score vectors.
Removing each of 28 required edges independently stopped construction.
The 339 headers and 875 list rows retained the seven known disagreements.
The 174 action bodies remained identical. Only related capability
evidence changed on 36 of the 5,605 rows. No new execution credit.
Worker admission, absent scores, overrides and live checks remain open.

## Reproduce

Use the retained comparison environment with RulesEngine aa55e1b,
DungeonOverMind cc7c3998, the approved PDF and the same Gold file.
Retain the previous observed.json from a successful replay. Use two
new directories in the task-owned output root.

```sh
export ORTRACE="$OUT/retained93" CSI="$OUT/retained-index.csv"
git show 69d699f:evals/semantic_lifting/srd_effects/catalog.csv > "$CSI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_casting
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_casting.study "$OUT/casting$seed" || exit 1
  cmp "$OUT/casting$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/casting17/program.json" "$OUT/casting93/program.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 671a0ef23a75bc3a5fd9b06e and 2a589bfb63a64381ab1171a3.
The 293 focused tests include an independent source with different
attribute labels and offsets, damaged edges and a catalog round trip.
