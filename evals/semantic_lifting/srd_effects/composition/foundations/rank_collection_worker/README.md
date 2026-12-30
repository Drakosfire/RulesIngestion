# Earned collection gains

RulesEngine #135 binds the four [schedules](../rank_collections/README.md)
to actual occurrences. A rank lookup with collection, source and
observed branches reports eligible choices at each local rank.
The optional picks input supplies complete groups of rank, rule and
selected identities. Omission is unknown. An empty set explicitly
declines an optional addition. Every observed selection must be
distinct within the same collection, even across grant sources.

The full control history earned 44 ordinary choices and 9 from the
specialization, excluding the unresolved simultaneous trigger. It
used a deterministic example selection at each opportunity. These 53
picks do not establish the contents of any actual book. The worker
does not infer collection access, preparation, copying or payment.
A synthetic guild archive also exercises the same reader.

Both hash seeds matched the printed windows for 20 ranks without
a selected branch, all 18 ranks with a selected specialization, and
4,180 ordered splits containing Wizard and one other class. The mixed
checks exhaust both orders of those two rank totals with other
branches left pending. They do not test every advancement sequence.
27 valid examples cover the cumulative history and seven declines.
20 invalid cases cover conflicting schools, missing entries, unknown
or premature sources, wrong cardinality and repeated choices.
Missing and modified companion programs were also refused.

Earlier selection, replacement and fixed-grant traces matched,
including 25,080 fixed-grant splits. Gold retained 174 action programs.
Only the four existing source rows gained catalog evidence.
Neither the spell count nor any execution status changed.

## Reproduce

Start with [the compiler setup](../rank_collections/README.md#reproduce).
Then use DungeonOverMind 8160cfa6 and RulesEngine 522efef with history.
Run from RulesIngestion. Keep generated inputs and bundles local.

```bash
export BKG="$OUT/book93/projection.gold" BKPROGRAM="$OUT/book93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_collection_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_collection_worker.study "$OUT/gained$seed" || exit 1
  cmp "$OUT/gained$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts cb3d00323732f359fb1e91a2 and c6cc0fe25298ac8c077c5cb9
agreed on the summary and traces.
