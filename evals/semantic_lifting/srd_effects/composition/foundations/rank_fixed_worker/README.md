# Fixed additions by earned occurrence

[Graph comparison](../rank_fixed_grants/README.md) supplies the
47 fixed links. RulesEngine #134 applies the same observed branch and
local rank tests as the milestone reader. The prior selection, roster,
replacement and 174 action checks still agree. No class, character
or spell names participate in worker dispatch.

Across 240 ranks with no branch observations (24 before choice,
216 due), 216 selected ranks and 25,080 ordered pairs, all results
matched the print-checked graph. The first two tracks covered 11
grants. The remaining ten tracks brought the total to 47, including
36 from eight additional features. The 422 two-track results with
a shared spell retained both sources. 48 invalid observations failed.
Missing and altered companion files never produced grants.

The single catalog adds supporting evidence on 45 spells and 17
feature and capacity records. No execution status changes. Acquiring
a fixed addition never prices a cast or rewrites an ordinary roster.
Variable selections, temporary grants and payment still require their
own decisions. The mixed replay covers all two-track rank splits with
eligible branches selected. It does not exhaust every subset of
simultaneous branch observations or legal ability score combination.

## Reproduce

Use the [previous inputs](../rank_fixed_grants/README.md#reproduce)
and DungeonOverMind 1020d064, then RulesEngine 2027320 with its history.
The first preflight stopped before execution because the existing
branch file gained a source check and a test. #794 pins both readers.
Keep 45344ed accessible in the engine checkout to verify that baseline.

```bash
export LFG="$OUT/fixed93/projection.gold" LFPROGRAM="$OUT/fixed93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_fixed_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_fixed_worker.study "$OUT/earned$seed" || exit 1
  cmp "$OUT/earned$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 3716095805093ad4c1dca8c0 and f258bd33e470ec7430c6e390
produced byte-identical summaries.
