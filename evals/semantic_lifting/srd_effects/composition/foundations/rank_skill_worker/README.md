# Core training through the installed worker

The worker admitted the skill program only beside the sealed starting
assignment and progression programs. For the first rank it combines a
fixed award with a selection, preserves both owners on overlap and
adds the rank contribution once. A separate synthetic crew uses two
attributes and different bonuses. No identity dispatch is required.

With Fighter and Wizard as the development controls, the same binary
matched ten more class domains, all 5,032 choice and background pairs,
1,628 overlaps and 90,576 values. It refused 120 malformed observations
and rejected a mixed request and a modified bundle. Earlier rank and
dice answers matched after restart. The reference reads the previous
class rows and uses the independent level-one ability map. The test
uses one fixed six-score vector and first rank. Its overlapping modifier
pairs do not independently discriminate every ability link. The
comparison checks the returned axis explicitly as well.

The single catalog links 51 sources. It grants no complete execution
credit. The baseline omits other sources of training, Expertise,
ability substitutions, later ranks, conditional bonuses and any
replacement decision. Never replace a printed skill with this subtotal.

## Reproduce

Use [the skill comparison](../rank_skills/README.md#reproduce) and its
environment. Check out DungeonOverMind cc9a1804, RulesEngine b554caf
at E and a clean Buddy 1aa8eb12d9ad at SKHOST. Keep private outputs
outside version control.

```bash
export SKPROGRAM="$OUT/skills93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_skill_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_skill_worker.study "$OUT/skillEngine$seed" || exit 1
  cmp "$OUT/skillEngine$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/skillEngine17/observed.json" "$OUT/skillEngine93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts fe2c7c0d6429f08188d799dd and 698bc115a4dcdec5444b1574
matched. The catalog test removes this increment, checks the prior
digest, and requires a byte-identical rebuild using rank_skills.
