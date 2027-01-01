# Payment across spell sources

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/882) ·
[Prior comparison](../rank_mixed_casting/README.md) ·
[Results](summary.json) · [Single catalog](../../../catalog.csv)

The two directions were already explicit on multi_pact_slots.
[Two endpoint relationships](roles.json) connect the named features
to their payment schedules. One reaches the independent class through
its existing pool edge. The other reaches the shared contributors using
the common slot expenditure rule. No spell names occur in the bindings.
The graph compiler checks the feature evidence, preparation and minimum
tier prerequisites, cost and complete ownership before writing the
directed routes. The accounts digest preserves the original schedules
and clocks. The current profile supports one two-feature exchange.

## Measured results

The earlier observations were reused with their digests and compared
per action. We reopened the extended graph and recomputed all 53,769
schedules against printed controls and checked the 174 prior programs.
Across all 25,080 ordered two-class splits, 18,320 eligible shared-source
observations had a compatible independent tier. Another 4,568 had an
independent source and a compatible shared tier. Bane contributes 3,420
of the 22,888 possible alternatives. The other 29 actions use the same
terms. All 12,708 equal-tier matches survive. Both hash seeds yielded
identical graph, program and summary bytes.

The local class menu and the supported tiers of each installed action
are separate constraints. A higher tier never makes a spell available
early. The alternative counts assume positive selections and collection
evidence. No balance has been observed or spent. No spell completion
credit is due. The independent worker replay must enforce both conditions
before returning payment alternatives to Buddy.

A one-way control uses unrelated battery and reserve roles. Synthesizing
the reverse would produce a second route and fail the test. Fifteen
mutations of the real evidence or prerequisites failed closed. This is
why the host must use the directed terms even if both accounts have
equal capacity and tier.

## Reproduce

Follow the [mixed comparison setup](../rank_mixed_casting/README.md)
through the two worker runs. Use DungeonOverMind 8c1a7fd7,
RulesEngine c9bcc622 and Buddy 1ba470c6ee05 as the later host reference.
Retain the original mixed host archive. Run from RulesIngestion.

```sh
export XPT="$OUT/mixed93" XPI="$OUT/mixed-index.csv"
export XPHOST="$OUT/shared-casting-10495"
git show ef61f86:evals/semantic_lifting/srd_effects/catalog.csv > "$XPI"
mkdir "$XPHOST"
q=apps/live_control_server/services
for p in "$q/class_occurrence.py" "$q/combat_cast.py" tests/test_class_occurrences.py tests/test_cast_permissions.py
do
  git -C "$BUDDY" show "1ba470c6ee05:$p" > "$XPHOST/${p##*/}"
done
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_payments.study "$OUT/payments$seed" || exit 1
  cmp "$OUT/payments$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_payments/summary.json || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/payments17/$f" "$OUT/payments93/$f" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts ebacff1874d907c7d65e75db and 440d63299ab6515d4ec7eaba.
