# Separate replacement rules on the same class

Gold already records the six clauses. Link each through feature ownership
to exactly one tier-zero class list. For one clause the only list reference
is a source field. Other clauses rely on a concept edge. Require the two
to agree when both exist. Three clauses include counts and growth, which
must agree with the existing class table. Reopen Gold and compile a
companion port tied to the exact progression program. Existing readers
still see the original progression bytes.

Wizard and Cleric both refresh ordinary prepared choices after a Long
Rest. Only the former can replace a cantrip then. The latter can change
one at an advance in that class. Four additional class rules transferred
on the same compiler. The six printed clauses independently agreed at
120 ranks. That yields 20 permitted rest windows, 95 permitted adjacent
advances and 12 growth steps. Paladin and Ranger have no ordinary
cantrip column. Separate grants from other lists require separate
evidence. No action or casting credit.

Thirty damaged joins failed. All 174 action bodies matched. This stage
proves policy compilation only. Runtime replay must validate complete
sets, preserve the prior roster and prepared traces, and distinguish
earned additions from replacements.

## Reproduce

Start from the [roster setup](../rank_roster/README.md#reproduce)
with DungeonOverMind c38f4bc9 and the same pinned inputs.

```bash
export LCI="$OUT/roster-index.csv"
git show 882ce18:evals/semantic_lifting/srd_effects/catalog.csv > "$LCI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_cantrip_changes
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_cantrip_changes.study "$OUT/free$seed" || exit 1
  cmp "$OUT/free$seed/summary.json" "$d/summary.json" || exit 1
done
```

Receipts 9089bdd618962b15fe8b8b2d and 29b4965f374c8cfa3801bb8c
matched on program, projection and summary. The initial comparison
336f6fb0a08479cf572e156e gave the same results before hardening
the contradictory list check.
