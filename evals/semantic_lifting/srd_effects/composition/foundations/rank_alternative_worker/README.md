# Observed choices within earned features

An occurrence can contain several alternatives. Earning its heading
does not grant every option. A later heading can likewise be due while
the prerequisite for a particular improvement is still unknown.
Use the exact identities under the [compiled feature](../rank_alternatives/README.md).
Even when two choices have the same name, one cannot satisfy the other.

## What changed

[RulesEngine 136](https://github.com/Drakosfire/RulesEngine/pull/136)
accepts a companion bound to the same progression. Resolve the ordinary
track and branch schedule first. Only earned decisions appear. Keep
missing observations pending and show no dependent result. Qualify
each later requirement against its own track level and selected option.
Reject invalid observations together. No name matching or implicit
first option. A separate crew example needs two of three choices on
one branch and a later upgrade, independent of the SRD.

The frozen Buddy adapter matched independent printed expectations at
240 class levels and 25,080 ordered two-class splits. Ranks describe
input positions, not proof of legal advancement. The two affected
tracks were tested exhaustively including omissions, 288 single-class
and 11,988 mixed submissions. Of the resulting feature occurrences
24,704 were unanswered and 1,374 later qualifications were observed.
37 invalid selections or branches were rejected. A missing or
mutated companion failed closed. Restart cleared the prior picks.

The previous collection trace matched and 174 previous programs
survived. The single catalog credits 16 supporting records only.
No new fully executable benefit yet. This comparison establishes
which alternative was observed and qualifies, without awarding
training, spells, skill bonuses or damage. It also cannot settle
the two Hunter lists with rest-bound replacement.

## Reproduce

Follow [the compiler replay](../rank_alternatives/README.md#reproduce)
through both seeds. Retain the previous collection outputs, historical
Git objects and frozen Buddy adapter. Set E to RulesEngine bddde69 and
use DungeonOverMind c1185913. Run from RulesIngestion.

```bash
export FCOLD="$OUT/gained93" FCPROGRAM="$OUT/alternatives93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_alternative_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_alternative_worker.study "$OUT/conditional$seed" || exit 1
  cmp "$OUT/conditional$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts be70f6b4afee51b1f54cb36d and dcc45ff4cbd999ba1cdcc151 agreed.
