# Selection domains across ranks and training

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/818) · [Earlier binding](../binding/README.md) · [Live item boundary](../equipment_host/README.md) · [Confirmed sources](../rank_equipment_worker/README.md)

The original 161 may_master edges describe the initial single-class
population. They are accurate in that role. A permanent whitelist loses
19 choices when the Rogue gains the missing Martial training. It can also
overstate eligibility. A starting Wizard with a later Rogue level gets no
additional weapon training from that entry. Check the current contributors,
including independent grants, when a source requires proficiency.

The two rising capacities are local to class rank. Barbarian starts with
two kinds and reaches four. Fighter starts with three and reaches six.
Both allow one exchange on finishing a Long Rest. The other three offer
two qualified kinds and allow both to change. The Ranger paragraph crosses
the progression table and ends on page 59. Its older mechanics omit the
change event. The graph already preserves both pages. Link the later
witness to the Long Rest concept and keep the earned heading on page 58.
Do not treat revision edits as witnessed rests.

## Evidence

Check Fighter and Rogue first. Freeze the compiler. Transfer Barbarian,
Paladin and Ranger through the graph. Compare the two printed tables on
pp. 28 and 47, the five rule passages, and printed item categories,
including the 28 Melee entries. Compare all 3,800 item coordinates across
100 local ranks. Each source set is invariant across its own ranks while
the number selected may change. Match 161 starting pairs and 180 with all
weapon training supplied. This upper bound says nothing about a particular
actor's loadout. All 190 added relationships refused removal and endpoint
substitution. The previous 174 program digests remained unchanged.

The first printed reader missed the last Fighter row because a form feed
followed it. Strip the trailing page separator and require every row in
order. The first compiler grouped the two table cases and the three fixed
cases too tightly. Changing how capacity is earned must not implicitly
change the training gate or exchange limit. Exercise every combination
with charts and landfall. The SRD program remained byte-identical.

These are eligible definitions. The next proof needs worker validation
of selected subsets, multiple grants, change windows, invalid or missing
observations and the original first-level results. The live item port still
needs accepted choices, a ready item and a supported consequence. There
is no new mastery effect or promotion in the single catalog here.

## Reproduce

Complete the [prior worker comparison](../rank_equipment_worker/README.md#reproduce)
at 5bd0fcc. Keep the historical inputs. Use RulesEngine 819731e and
DungeonOverMind 980203e5 with this RulesIngestion revision.

```bash
export GTOUT="$OUT/kitWorker93" GTRINDEX="$OUT/gear-domain-index.csv"
git show 5bd0fcc:evals/semantic_lifting/srd_effects/catalog.csv > "$GTRINDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_mastery_domains
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_mastery_domains.study "$OUT/mastery$seed" || exit 1
  cmp "$OUT/mastery$seed/summary.json" "$d/summary.json" || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/mastery17/$f" "$OUT/mastery93/$f" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 7667ea9fcfb488bb62dc5d54 and 0f79a5d5e8161f5fb32a9dcd.
