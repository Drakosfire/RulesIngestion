# Construct starting scores

[Plan](plan.json) · [Single catalog](../../../catalog.csv) · [Comparison](summary.json)

The [original population study](../population/README.md) already
enumerated legal assignments. It called a Python choice validator with
a fixed list of backgrounds. The worker previously received final
scores. The missing step is a witnessed connection from assignment to
the method, adjustment domain and derived value table.

Keep the generated allocation port separate from the pinned progression
port in the common representation. Link to that exact progression digest
to reuse its modifier table and training axes. This leaves funding and
the previous progression release unchanged. The reviewed roles name
source anchors once. No origin names enter the compiler.

A link labelled mira_example describes only the Sage domain. Following
it for every origin would let an Acolyte increase Constitution.
Follow the selected background's own eligible dimensions. The four
definition witnesses include one earlier record with the list on the
record itself and three with a mechanics field. Require exactly one
list. Match labels to witnessed axes. Reordering an assignment can
preserve its effect but must still change its evidence digest.

## Verification

Starting with Acolyte alone, reintroduce Criminal, Soldier and Sage
individually. Only domains change. Reopen the joint graph and check
the four keys against all background records in the catalog. Compare
the three parameter sets and all 28 distributions with the earlier
selection code. Replay 720 permutations, 262,144 ordered purchase
vectors including 191,587 affordable vectors, and 1,296 roll outcomes
in that reference. Unspent points are permitted. The 2,177,280
standard assignment count includes class and species contexts. Those
two dimensions do not change this decision.

All 174 previously reconstructed action programs and the progression
digest matched. Replacing the role, object or witness of each of 14
links caused 42 refusals. This verifies compilation. It does not
verify runtime execution, historical scores or entire characters.

Receipts 2d77ff85d0373718fe36c84f and 71ae2174c767b79cb516cfd7
produced identical graph, program and summary bytes.

## Reproduce

Continue from [eligibility](../rank_eligibility_worker/README.md#reproduce)
with the same SRD, progression and environment, DungeonOverMind
4886e258 and the RulesIngestion revision containing this report.
Keep private outputs outside the repository.

```bash
export SXG="$OUT/grantWindow93/projection.gold" SXI="$OUT/before-scores.csv"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_scores
export SXPE="$(dirname "$d")/population/expected.sha256"
git show c05981e:evals/semantic_lifting/srd_effects/catalog.csv > "$SXI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_scores.study "$OUT/scores$seed" || exit 1
  cmp "$OUT/scores$seed/summary.json" "$d/summary.json" || exit 1
done
for file in projection.gold program.json
do
  cmp "$OUT/scores17/$file" "$OUT/scores93/$file" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank_scores.py
```
