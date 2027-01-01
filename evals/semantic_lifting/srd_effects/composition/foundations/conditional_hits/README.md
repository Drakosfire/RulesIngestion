# Composing a condition with an owned hit

[Preflight](https://github.com/Drakosfire/DungeonOverMind/pull/987) ·
[Source qualification](../conditional_hit_evidence/README.md) · [Catalog](../../../catalog.csv)

## Result

Wolf Bite and Stone Giant Boulder compiled first. Both share the existing
condition and movement semantics. The next 16 offers required only
reviewed Gold inputs under the frozen compiler. All 505 earlier programs
retained identical records. Reopening the projection produced 523 programs.
For the 429 printed strikes this means 283 profiles and 146 still held
at compilation. Only 265 individual profiles have installed evidence here.
The 62 installed parent offers keep their earlier grants. No live gains
until the worker and host verify the new dependency.

The definition owns an ordered property domain. An attack supplies its
upper bound. The compiler projects the accepted prefix and the shared
condition through the existing area grant reader. Use a hit on the
recipient as the trigger, independent of damage magnitude. The lifetime
belongs to the condition. The host cannot invent a missing size or immunity.
The synthetic test changes the property, movement values and price while
retaining the same effect. This demonstrates predicate flexibility only.

The first transfer run caught a manually mistyped ceiling for Giant
Crocodile Tail. The source and independent expectation both required
Large. Correcting only the submitted fact fixed it. Comparing damage
alone would have missed the error. Ten negative checks per offer
include an unbound domain, foreign owner, grant omission or substitution,
unknown threshold, duplicated role, immunity drift, termination change,
missing definition relation and substituted movement rule.

## Reproduce

Use [the prior environment](../conditional_hit_evidence/README.md) with
DungeonOverMind 5e40f925 and the matching RulesIngestion checkout.
Retain the frozen catalog CDI and original CAOUT and CCOUT.

```sh
set -e
git show dc62eba5:semantic_lifting/owned_strikes.py > "$ZZ/before-conditional-reader.py"
for seed in 17 93
do
 PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.conditional_hits.study "$ZZ/conditionalOffers$seed"
 cmp "$ZZ/conditionalOffers$seed/summary.json" "$F/conditional_hits/summary.json"
done
for f in projection.gold offers.json
do
 cmp "$ZZ/conditionalOffers17/$f" "$ZZ/conditionalOffers93/$f"
done
```

Receipts dd26d45911336242ac50f95f and 66915cafccbf79ad702b5618.
The gate freezes the previous reader. The control freeze binds the
candidate and includes the projector. Reverse transfer validation
gave the same bytes. Keep the previous checkout for earlier gates.
