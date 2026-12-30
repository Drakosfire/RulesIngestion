# Which awards change a score?

[Single catalog](../../../catalog.csv) · [Eligibility](../rank_feat_worker/README.md) · [Plan](plan.json)

The same 17 candidates have nine permanent improvement grants
and eight without a direct increase. Two additional increases
come straight from the 12 class schedules. Treat an award and its
benefit as separate relationships. A selection establishes who
earned it and when. An allocation records which dimensions change,
by how much and under which cap.

| Source | Allocation | Bound |
| --- | --- | --- |
| Ability Score Improvement | Two on one axis or one each on two distinct axes | 20 |
| Grappler | One on Strength or Dexterity | 20 |
| Five unrestricted Epic Boons | One on any axis | 30 |
| Irresistible Offense | One on Strength or Dexterity | 30 |
| Spell Recall | One on a mental ability | 30 |
| Primal Champion | Four each on Strength and Constitution | 25 |
| Body and Mind | Four each on Dexterity and Wisdom | 25 |

## What to reuse

Read the relations in both directions. The five unrestricted
Boons point to one benefit with five citations. The restricted
Boons and Grappler have references from the benefit back to the
owner. The unrestricted increase also mentions an ordinary
improvement to contrast the caps. Treating every mention as
ownership would create a false second benefit. Require the
reviewed direction and role, and check the entire set of owners.

The Monk has structured values. The Barbarian source on page 30
had only a claim and level. Its reviewed supplement supplies those
values once, anchored to the witnessed feature. Two independent
sources of numbers for the same grant are rejected. RulesEngine
should consume identical terms for both classes. The resulting
seven rules carry eight allocation patterns for eleven grants.
Nine transfer grants use the same compiler as the two controls.
This comparison uses one reviewed population and is not a blind
prediction of unfamiliar semantics.

Both seeds preserved all 174 earlier programs and the pinned
starting and election contracts. Each missing edge failed closed.
A separate vehicle test exercises different axes and caps.
This measures compiled relationships only. Verify prerequisite
order, previous scores, saturation and repeated awards in the worker.
No item, transformation, replacement, optional award, multiclass
sequence or other feat benefit is certified by this measurement.

## Reproduce

Follow the [preceding compilation](../rank_feat_choices/README.md#reproduce).
Use DungeonOverMind 6b0d0c83 and the catalog at RulesIngestion
f2bb66e. Keep the source and generated programs private.

```bash
export AXG="$OUT/featChoices93/projection.gold" FTPROGRAM="$OUT/featChoices93/program.json"
export AXI="$OUT/feat-499.csv"
git show f2bb66e:evals/semantic_lifting/srd_effects/catalog.csv > "$AXI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_advances
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_advances.study "$OUT/advance$seed" || exit 1
  cmp "$OUT/advance$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/advance17/program.json" "$OUT/advance93/program.json"
cmp "$OUT/advance17/projection.gold" "$OUT/advance93/projection.gold"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 76d37b24a1ed22d193e8693e and 721b89baf863ff12688992db matched.
