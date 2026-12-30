# Comparing tier-zero changes separately

[Gold](../rank_cantrip_changes/README.md) and RulesEngine #133 share
the same removal and growth comparison as prepared choices. The rules
are scoped to the source and the group. Wizard can change one cantrip
at a Long Rest. Cleric can change one on taking a Cleric level. Their
prepared policy by itself cannot distinguish them. Bard, Druid, Sorcerer
and Warlock transferred after those two controls. The unchanged worker
also compared unrelated token choices in its unit suite.

Across six sources, 120 rest and 114 local advancement windows plus six
initial choices covered all 1,320 eligible cantrip coordinates. The
comparison returned 676 within budget and 1,280 over budget. These are
probes, including overlaps and permutations. Another 1,440 malformed
proposals failed. The two classes without a regular pool exposed no rule.
All 228 mixed probes agreed on both orderings, including 12 growth steps
covered in the single-source run. Replacing one and learning an additional
choice on the same advance are independent.

Both seeds preserved the previous prepared comparison trace, the 10,223
roster sets, the 54,240 printed coordinates and 174 existing actions.
The absent companion refused comparison and a changed byte failed startup.
All 148 engine tests passed. The single catalog marks 18 evidence links.
Zero new complete spells. An allowed comparison requires a stated event
and complete before and after choices. It establishes neither an actual
rest nor how a previous list was acquired. Do not treat a correction to a
sheet as a change of prepared spells.

## Reproduce

Use the [Gold replay](../rank_cantrip_changes/README.md#reproduce) with
DungeonOverMind 4b97c8ec and RulesEngine 45344ed. Use the same paths
including LRHOST and CHHOST. Keep raw outputs local.

```bash
export LCG="$OUT/free93/projection.gold" LCPROGRAM="$OUT/free93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_cantrip_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_cantrip_worker.study "$OUT/replay$seed" || exit 1
  cmp "$OUT/replay$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 93d47b52ecc0e46037fd0133 and ff980670365bc55e94adddf0
had byte-identical summaries. No provider or live writes.
