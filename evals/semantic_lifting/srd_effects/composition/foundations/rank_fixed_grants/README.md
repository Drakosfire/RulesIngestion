# Fixed additions to an earned list

Six direct features and four tables give 47 grants of 45 different
spells. Aid comes from Life and Devotion. Command comes from Draconic
and Fiend. Preserve both sources even when the displayed name matches.
The rank is local to each source. Devotion advances at 3, 5, 9, 13
and 17. Do not infer its thresholds from the other three tables.

Druidic and Life supplied 11 control links. The same compiler handled
36 more across eight features. Devotion needed an explicit grant mode
and rank basis on its existing Gold table. Warlock had a split PDF
citation straddling the class table. Verify both original fragment
hashes against the existing joined witness, keep the locators and cite
that witness. The print check reads headings, lists and exemption
clauses independently of the compiled thresholds.

Reopening the projection preserved the progression and replacement
program digests and all 174 existing action bodies. The exact edge
comparison rejected 235 removals, mutations and duplicates.
These results establish definitions only. Actor eligibility still
requires earned occurrences and actual subclass selections. Free uses,
other feature effects, casting and payment are separate decisions.
Selectable discoveries, changing terrain, mastery and signature choices
remain outside this fixed subset.

## Reproduce

Follow the [cantrip worker setup](../rank_cantrip_worker/README.md#reproduce)
with DungeonOverMind a44df94e. Keep graph inputs and outputs local.

```bash
export LFI="$OUT/change-index.csv"
git show 47c32dd:evals/semantic_lifting/srd_effects/catalog.csv > "$LFI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_fixed_grants
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_fixed_grants.study "$OUT/fixed$seed" || exit 1
  cmp "$OUT/fixed$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 612f051ffd65dcdbabc35cd3 and 87a313fa94d1f38a4decf97d
matched on projection, program and summary. Initial check
759b42d38bbb4eaa5b65eb70 preceded duplicate and rank hardening.
