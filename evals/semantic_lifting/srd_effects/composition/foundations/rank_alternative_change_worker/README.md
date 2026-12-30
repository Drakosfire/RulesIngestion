# When a change is legal

[RulesEngine 137](https://github.com/Drakosfire/RulesEngine/pull/137)
uses the [same alternative program](../rank_alternative_changes/README.md)
for a current observation and a read-only change proposal. Supply
branches with picks for a snapshot, or branches, event, before and
after for a comparison. Both endpoints use the same earned schedule.
Missing observations can stay missing. Correcting an omission does
not count as replacing a choice. Require an actual exchange, retain
all other observed groups and check each changed group against the
exact event. Return its concept and recompute dependent qualifications.

SRD 5.2.1 p. 61 requires the Hunter branch and local Ranger levels
three and seven. A single eligible subclass is still a choice.
A generic refresh cannot witness a named rest. Neither a validated
comparison nor a corrected sheet creates a rest, advances time,
spends resources or applies the four tactical benefits.

## Results

Across 20 Ranger levels, 140 snapshots included every combination
of answers and omissions. Both short and long rest completions were
checked for every ordered pair of these snapshots at each level.
184 comparisons changed only Hunter’s Prey, 168 changed only Defensive
Tactics and 112 changed both. The latter two groups transferred with
the same loaded worker. Another 1,900 requests were refused, including
no-ops, missing observations, wrong branches, mixed fixed and mutable
changes, and bad events. The 4,180 two-class placements check available
headings with picks unanswered. These placements test rank arithmetic
and ownership, without claiming every build satisfies prerequisites.

The previous replay matched in full. All 174 previous programs were
preserved. Only related_capability changed on six catalog rows out of
5,605. No new fully executable benefit. A synthetic crew test changes
course at a watch or voyage boundary and gains or loses the associated
qualification in the same query.

## Reproduce

Run [the preceding derivation](../rank_alternative_changes/README.md#reproduce)
at c0699bb. Keep the original inputs and outputs. Set E to RulesEngine
ad1d906, use DungeonOverMind 9ceacd3a, and return to this RulesIngestion
revision. Keep the historical Git objects available.

```bash
export HTOLD="$OUT/conditional93" HTPROGRAM="$OUT/windows93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_alternative_change_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_alternative_change_worker.study "$OUT/rechoice$seed" || exit 1
  cmp "$OUT/rechoice$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
(cd "$E" && cargo test --locked --offline --features controls)
```

Receipts cc0c2639b0307f019c11acff and b0e544c06ade087412d224ef agreed.
