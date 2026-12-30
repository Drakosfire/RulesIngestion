# Worker capacity replay

[Registration](plan.json) · [Source comparison](../rank_pools/README.md) · [Result](summary.json)

Two runs 8a8f5ea8157119bf2baaf342 and 81805df08e8bc233dbb4c8d3 reproduced
the complete expectation digest through Buddy's installed worker pipe.
The common cases generator supplies only ranks. The host never runs
the inspector or the source reader. The worker retains the actual
owners in the response. The held branch contains no authoritative
rank. The independent result survives the hold. This distinction
matters when another class provides Pact Magic.

Both runs cover all 53,769 capacity probes, the earlier 786,048
score decisions and 25,379 rank and threshold checks. An altered
release failed to start, the previous release refused the new request,
eight invalid observations were rejected and the printed example
replayed after restart in the opposite order. No balance changed.
Preserve these tests when extending preparation or payment.

## Reproduce

Use [the source replay](../rank_pools/README.md#replay) including PINDEX,
ENTRYPROGRAM and the private generated artifacts, DungeonOverMind
71d9a56e, clean Buddy 15e85baffb015d4e5d9c35d867242e1bccd2b6a6 as PHOST
and clean RulesEngine f0befc4 as E. Run from RulesIngestion.

```bash
export POOLG="$OUT/pool17b/projection.gold" POOLPROGRAM="$OUT/pool17b/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_pool_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/pw$seed" || exit 1
  cmp "$OUT/pw$seed/summary.json" "$d/summary.json" || exit 1
done
```
