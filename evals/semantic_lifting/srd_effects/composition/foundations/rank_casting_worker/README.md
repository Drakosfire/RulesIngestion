# Base casting values in the rank worker

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/874) ·
[Prior comparison](../rank_casting/README.md) ·
[Worker](https://github.com/Drakosfire/RulesEngine/pull/142) ·
[Catalog](../../../catalog.csv)

The installed worker now accepts observed scores alongside the existing
rank request. An owner chooses its own attribute. Total level supplies
the shared bonus. At Cleric 3 / Wizard 2, Wisdom 16 yields +6 and DC 14
for Cleric. If Intelligence is missing, the Wizard row retains its axis
and has no numbers. Filling in 12 yields +4 and DC 12. Borrowing Wisdom
or silently assuming a score would make the comparison misleading.

## Findings

Both seeds matched the independent reference across 240 single ranks,
25,080 ordered pairs and 4,800 score cases. The two control sources
transferred to the other six with the same reader. The 65 input availability
cases exercised missing and shared attributes. The worker rejected 18 malformed
requests or missing or altered program cases and recovered on restart.
The previous option trace was identical. The comparison rechecked all
875 list memberships and 174 prior programs. The seven existing list
disagreements remain unresolved.

The program contains no individual spell registration. The comparison
updates only evidence on 36 of 5,605 rows. Neither a match nor a printed
exception proves a character has learned, prepared or can cast a spell.
Live sheet display remains a separate acceptance check.

## Reproduce

Retain the previous comparison environment and artifacts from
RulesIngestion 421cd03 including the retained-choice trace. Use
DungeonOverMind 8ed9aae5 and RulesEngine 73c340e with full Git history.
Use fresh output directories and run serially with assertions enabled.

```sh
export CWI="$OUT/casting-index.csv" CSPROGRAM="$OUT/casting93/program.json"
git show 421cd03:evals/semantic_lifting/srd_effects/catalog.csv > "$CWI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_casting_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_casting_worker.study "$OUT/castingWorker$seed" || exit 1
  cmp "$OUT/castingWorker$seed/summary.json" "$d/summary.json" || exit 1
done
for file in cases.json observed.json summary.json
do
  cmp "$OUT/castingWorker17/$file" "$OUT/castingWorker93/$file" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 72950d65aa051d2b000beab1 and b9c582caa8a530b684707b2a.
All 294 focused tests passed.
