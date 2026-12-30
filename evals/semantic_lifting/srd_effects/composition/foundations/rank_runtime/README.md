# Read-only rank resolution in RulesEngine

[Registered comparison](plan.json) · [Frozen graph program](../rank_axes/README.md) · [Results](summary.json) · [Single catalog](../../../catalog.csv)

Both seeds match the complete printed rank trace. The Rust reader
accepts the exact 52,946-byte program once at worker startup. It reads
an aggregate threshold or an ordered list of distinct track ranks with
a corroborating total. No class, creature, spell or item name selects
a handler. Points alone cannot establish class rows.

- 240 single inputs and 25,080 ordered pair inputs matched the prior
  trace including all local values and printed blanks. The 37 mixed
  permission controls matched class slots and total proficiency.
- 59 threshold checks include every exact threshold, the next point
  and one point below each nonzero threshold. A restart reproduces
  the same result. Missing artifact, malformed totals, unknown and
  duplicate sources and other invalid requests produced 13 refusals.
  A modified program failed admission at startup.
- Buddy's existing private worker transport ran against a disposable
  bundle. The 71 provider tests on the existing bundle remained identical.
  The application has no new deployed caller in this comparison.

The trace is the oracle. It compares complete output values, not merely
the number of accepted inputs. The host still owns identity, sheet
revision and resource observations. Rank resolution cannot authorize
choices, extrapolate eligibility or restore spent uses.

## Reproduce

Use the [rank environment](../rank_axes/README.md#replay) and
DungeonOverMind at 9fcbd38f. Set E to the clean RulesEngine change
ef45754 and U to the same frozen Buddy worktree used for the earlier
host comparison. In RulesIngestion run

```bash
export PRANK="$OUT/ra17/program.json" RANKG="$OUT/ra17/projection.gold"
export RINDEX="$OUT/rank-runtime.csv"
git show 72ed188:evals/semantic_lifting/srd_effects/catalog.csv > "$RINDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_runtime
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/rt$seed" || exit 1
  cmp "$OUT/rt$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank_runtime.py
```

Keep the bundle, source book and generated tables private. No new
inference, live character writes or catalog promotions.
