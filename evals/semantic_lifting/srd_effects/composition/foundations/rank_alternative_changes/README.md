# When an earned option can change

SRD 5.2.1 p. 61 gives the Hunter two decisions at different Ranger
levels. Each permits switching to the other option on finishing a
short or long rest. Both the options and the two event concepts
were already in Gold. Reading just pick_count would silently miss
these decisions. Relaxing that field to accept choice_count alone
would lose the replacement restriction.

Use the existing alternative port. Require the branch owner and both
options at the same occurrence, reverse feature links and a complete
match between the declared events and cited concept links. Keep
the event name and the underlying concept distinct. Wider selection
sizes remain held until the allowed number of changes is known.

The rank-three control was compiled first. With the compiler frozen,
rank seven transferred with no Gold edits. This covers both definitions
with replace_events in the pinned graph, four options, four windows
and six catalog sources. All four earlier groups matched, all 174
previous programs survived and 24 invalid mutations were rejected.
A crew changing course after a watch or voyage tests the same rule
outside this configuration.

This proves derivation only. It neither observes a rest nor authorizes
a particular exchange. No new playable features or catalog status
changes. Record corrections separately from gameplay changes.

## Reproduce

Run the [prior comparison](../rank_alternative_worker/README.md#reproduce)
at RulesIngestion 4918707. Retain its inputs, including FCOLD and
FCPROGRAM. Keep RulesEngine at bddde69 and use DungeonOverMind a9aab6ed.
From this RulesIngestion revision with those historical objects available:

```bash
export HTINDEX="$OUT/feature-index.csv"
git show 4918707:evals/semantic_lifting/srd_effects/catalog.csv > "$HTINDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_alternative_changes
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_alternative_changes.study "$OUT/windows$seed" || exit 1
  cmp "$OUT/windows$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/windows17/program.json" "$OUT/windows93/program.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts a1cb9346f4e1a80ca08623d5 and c2b80fe84490aa290e252262 agreed.
