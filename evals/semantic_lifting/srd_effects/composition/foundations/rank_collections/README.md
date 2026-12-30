# Earning choices in a collection

Wizard starts with six level-one selections. Two more per Wizard level
after the first yield 44 ordinary picks through level 20. Use that
class's own slot table. A higher combined slot cannot expand the
choices. Existing book membership can support preparation without
proving how a spell was acquired. Keep these decisions separate.

The starting pool and the growth feature converge on the same
spellbook. Two additional relationships from Evocation Savant reuse
that destination and narrow the list to 31 supported identities.
Compare 2,758 ordinary spell/rank pairs and 176 school-filtered
pairs against the independent printed headings, lists and local slot
rows. The latter includes the initial choice window once. These counts
measure available alternatives, never spells earned.

- The specialization adds two Evocations up through level two at
  Wizard 3. Later local tier gains at 5, 7, 9, 11, 13, 15 and 17
  each allow one optional Evocation up to the new ceiling.
- At 3 the feature and the tier arrive together. The text gives no
  within-event order. Keep an additional same-event choice unresolved.
- Flaming Sphere has a school disagreement. Phantasmal Force lacks
  a matching list entry. Neither enters the supported pool.
- No copying, replacement book, past picks, casting or payment is
  inferred. This step builds schedules. Worker checks follow separately.

Gold round-trip preserved the progression, cantrip and fixed digests
and 174 earlier programs. All 36 schedule corruptions were rejected.
The synthetic test changes owner, thresholds, domain and school.
The compiler still reads the current Gold vocabulary for books.

## Reproduce

Use [the fixed worker inputs](../rank_fixed_worker/README.md#reproduce)
with DungeonOverMind 512657e7 and RulesEngine 2027320.

```bash
export BKI="$OUT/fixed-index.csv"
git show 432f66d:evals/semantic_lifting/srd_effects/catalog.csv > "$BKI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_collections
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_collections.study "$OUT/book$seed" || exit 1
  cmp "$OUT/book$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 5ce2ba53c2ddfe2bfd1f6fad and bc825875a5d71f2c3f2d7894
agreed byte for byte on projection, program and summary.
