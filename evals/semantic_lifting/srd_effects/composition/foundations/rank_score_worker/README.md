# Starting score decisions through Buddy's worker pipe

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/749)
· [Compiler](../rank_scores/README.md)
· [RulesEngine #119](https://github.com/Drakosfire/RulesEngine/pull/119)
· [Single catalog](../../../catalog.csv)

The rank reader already owns the ability dimensions and the full modifier
table. Admit the separate assignment port against the exact progression
digest. This leaves earlier rank and funding programs unchanged.
Read starting_scores.json separately from the existing damage allocator.

The host comparison uses the old starting choices as the reference.
The worker never reads the Python choice generator. Compare final values,
all modifiers and unspent points on every success. Check refusal on every
over-budget vector. Background distributions rotate across the budget
and dice tests. Every standard permutation crosses every distribution.

| Input | Outcome |
| --- | --- |
| 720 assignments across 28 distributions | 20,160 matched |
| 262,144 ordered purchases | 191,587 accepted and 70,557 rejected |
| 1,296 four-die patterns mixed with five other rolls | All matched after reassignment |
| 172 disallowed distributions and 13 malformed inputs | All refused |

A missing assignment file keeps the old rank lookup working. A changed
file prevents startup. Restart preserves responses. A two-dimensional
synthetic game with repeated fixed values exercises the same evaluator.
Rolled assignments require all observed dice. Recorded totals alone
remain sheet observations. None of these checks proves a full build.

[The catalog](../../../catalog.csv) appends evidence to the five source
roles and the four origin records. Removing the nine links restores
the complete prior catalog. No action or spell credit changed.

## Replay

Continue from the compiler replay using DungeonOverMind 57156c1c,
RulesEngine 65a9539 as E and Buddy 43909837c90f as SXHOST.
Keep the private bundle and generated outputs outside the repositories.
Use the environment of the earlier eligibility worker for the Python
packages and Cargo cache.

```bash
export SXPROGRAM="$OUT/scores93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_score_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_score_worker.study "$OUT/scoreEngine$seed" || exit 1
  cmp "$OUT/scoreEngine$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/scoreEngine17/observed.json" "$OUT/scoreEngine93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts d473fd87f59ce55bf532cdff and d56b1e5ab04537154f9da980
matched. Rebuild this catalog increment with catalog.rank_scores on
catalog.read of SXI. The catalog test checks the previous digest and
byte-identical replay. Players integration and a saved revision still
need their own checks.
