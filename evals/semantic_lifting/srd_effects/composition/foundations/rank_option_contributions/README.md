# Contributions attached to earned options

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/828) ·
[Earned choices](../rank_alternatives/README.md) ·
[Ranked selection replay](../rank_mastery_worker/README.md)

The option already knows its track, grant, required rank, evidence,
extra cantrip count, tested ability, two skill references, contributing
ability and minimum. The prior worker could verify a selection but
the ordinary roster still used the printed class column alone.
A Cleric who chose Thaumaturge would see the same limit as a Protector.
Training and Expertise alone cannot account for the additional bonus.

Reuse the existing graph. In this SRD vocabulary the local counter
field embeds the class key. Resolve it against the witnessed owner
and the existing list column. Reject a foreign list or a capacity
that would overrun its eligible domain at any level. Reconcile the
named skills with the actual links before emitting stable keys. The
ability of the check and the ability determining its bonus differ.
The minimum applies to that contribution alone. Retain both owners
when two selections qualify Arcana. Combining competing contributions
requires its own ruling or verified policy.

## Results

Cleric supplied the development control. With the reader frozen,
Druid transferred without changing the graph or adding a second
adapter. Across all 40 levels, the two lists have 7 and 11 eligible
cantrips respectively, giving 360 membership checks. The original
printed comparison verifies all 339 identities, list membership
and base counts. The extra one comes from pages 37 and 42. Test all
18 typical skill links at every level for 720 comparisons. Arcana
is shared, while Religion and Nature distinguish the grants.
Removing each of eight source links in turn caused refusal.
All 174 earlier programs matched. Both seeds agreed byte for byte.
The 281 focused tests include an independent pilot and routes example.

The two choices are the complete population with this field pattern
in the pinned graph. Blessed Warrior and Druidic Warrior grant choices
on another list. Magical Discoveries, Pact of the Tome and fixed grants
have different membership or ownership constraints. Jack of All Trades
depends on other uses of proficiency. Primal Knowledge permits an
optional ability change during an active effect. None of those are
equivalent to a flat addition to an existing list or skill check.
No change to catalog execution status. Worker qualification against
observations, overlapping checks, legal roster changes and live
presentation remain separate. No spell or rest has been granted.

## Reproduce

Follow the previous replay with RulesEngine 208893a and
DungeonOverMind 99dae679. Keep the earlier starting skill program
in SKPROGRAM. Use RulesIngestion and Research/preflight on PYTHONPATH.
Buddy's evals package can shadow the research namespace.

```bash
export OCI="$OUT/mastery-result-index.csv"
git show d09a066:evals/semantic_lifting/srd_effects/catalog.csv > "$OCI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_option_contributions
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_option_contributions.study "$OUT/options$seed" || exit 1
  cmp "$OUT/options$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/options17/program.json" "$OUT/options93/program.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts d172df07bfd5e7445cffdcea and 5d493238bf810a745c98ef49.
