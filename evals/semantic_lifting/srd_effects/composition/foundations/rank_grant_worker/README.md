# Training at the time of an award

Eligibility depends on the order of awards. Start with the existing
skill subtotal and each independent source. Ask the rank worker which
features occurred under the observed class and branch. At each rank,
apply grants before upgrades. A skill acquired later cannot qualify
an earlier upgrade. Exclude prior upgrades. Preserve separate awards
and tool identifiers, and apply a trained bonus once. An unfinished
decision returns only the next domain. A shortage remains visible.
The printed sheet is independent.

[RulesEngine #122](https://github.com/Drakosfire/RulesEngine/pull/122)
uses this operation on all ten grant sources. The unrelated crew test
uses a factor of three. On the installed transport the development
controls were Rogue and Human. The remaining eight sources used the
same binary. All twelve award occurrences appeared across the
comparison. The full 240 single-class rank sweep uses one seeded
selection per class and a single background. A separate Bard
exercises the selected subclass. This is systematic boundary coverage,
not every character choice.

With observed ownership, the 18 skills and 37 named tools yield
26,235 distinct triples for Skilled. Of these, 17,649 mix tools and
skills. In the fixed Fighter example, 5,410 share a skill with prior
training. The award remains visible but the bonus counts once. The
test also checks two distinct instances of the same elective.
Twenty-four malformed or ineligible requests were rejected. A changed
bundle refused startup. Earlier rank, score and skill requests matched
across restart. Each of 44 source or owner entries gets an evidence
link in the single catalog. No whole-definition credit changes.

Explicit observations are essential. A recommendation never proves
ownership. This replay trusts the reported elective and acquisition
rank. It does not establish legal feat selection, cross-class order,
substitution rules, tool use or conditional changes to an actual roll.
An unknown subclass stays pending. Reconstruct from the revision's
selections rather than carrying totals forward.

## Reproduce

Use [the previous comparison](../rank_grant_choices/README.md#reproduce)
and its inputs, including SKHOST. Check out DungeonOverMind fd09c18d,
RulesEngine 2f5cf4d at E and Buddy 4d7e0537180f at GKHOST. Keep the
source, graph and generated program outside version control.

```bash
export GKPROGRAM="$OUT/grantChoices93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_grant_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_grant_worker.study "$OUT/grantEngine$seed" || exit 1
  cmp "$OUT/grantEngine$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/grantEngine17/observed.json" "$OUT/grantEngine93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 83902e4aad8f8a783ddb5b3a and 8fd8197dc5de8cf8a5d17ce8
matched. The catalog test strips the new links, verifies the prior
digest and requires byte-for-byte reconstruction.
