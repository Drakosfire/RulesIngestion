## Qualify the recipient of a restricted item

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/889) ·
[Printed requirements](../rank_attunement/README.md) · [Single catalog](../../../catalog.csv)

### Goal

Compile the printed prerequisite into source selectors over actor facts.
The scope is whether an actor meets a heading prerequisite. The result
cannot grant the item, create a bond, authorize its use or award a
completed item. Keep a heading with no requirement distinct from a
match. A missing relevant fact leaves a restriction unresolved unless
a different alternative has a positive witness.

1. Reuse the joined graph and scoped monster tag witness. Recover the
   missing typed links to qualifying classes, permitted spell sources,
   species and other item definitions. Retain the source at each join.
2. Use an unrestricted bond, a class group, a spellcaster, a disjunction
   of unlike facts and an omitted heading as controls. Freeze. Evaluate
   transfer on every remaining heading and reject weakened alternatives,
   lost evidence, duplicate relationships and mutated facts.
3. Reopen the joined graph, preserve prior actions and payments, then
   check the result against the registered Rust worker boundary.
   Preserve the distinction between an eligible recipient and an
   observed bond at the encounter time.

### What transferred

The initial freeze (08ca5d5a211ab62ae676e44d) projected 253 of 253
remaining headings after five controls. This is a closed population
comparison. The English construction vocabulary and independent
expectations were reviewed against this edition. This test does
not establish discovery on an unseen book.

Of 258 headings, 118 omit an attunement requirement. Another 119
require a bond without a recipient qualifier. Keep both observations
distinct from an active bond. For the remaining 21 the compiler
produced the same source selectors as the five controls.

* Thirteen class groups accept matching class membership or a
  matching monster tag scoped to this prerequisite. Such a tag
  cannot grant a class level, spell progression or unrelated feature.
* Seven require a spell from a trait or feature. Item-only magic
  supplies neither witness.
* One allows a species or a current bond with another item.
  Possession alone cannot establish that second fact.

The monster rule crosses a page. The overlay checks both physical
fragments before joining the existing unit. A heading can still have
only a physical locator for its body. Bind the header unit and its
definition witness independently. Review found that verifying the
heading alone could miss a changed prerequisite. The release also
pins the rules and provider definitions and rechecks the heading
relationship. Ten mutations failed closed. An unrelated guild
fixture exercises the same selectors without any SRD vocabulary.

The two release runs (39aa262cf2ae9d6e5b5538aa and
90bd99b20acfd4d79f22ae3c) preserved 1,292 evidence owners,
174 programs and directed payment terms. The [summary](summary.json)
describes compilation. There is no new completed item. The next
check belongs to RulesEngine and needs known-empty, unobserved,
conflicting and independently satisfied alternatives. Missing facts
remain unresolved. Actual attunement, capacity, benefits and
live state are separate.

### Replay

Follow [the previous setup](../rank_attunement/README.md) through
requirements93. Use DungeonOverMind fa46c2e4 for this registration
and export E as the matching RulesEngine checkout. The plan pins
the operations and applicability files. Use fresh output paths.

```sh
export AQD="$OUT/requirements93" AQI="$OUT/qualification-index.csv"
git show c798c77:evals/semantic_lifting/srd_effects/catalog.csv > "$AQI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_qualification.study "$OUT/qualification$seed" || exit 1
  cmp "$OUT/qualification$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_qualification/summary.json || exit 1
done
for file in projection.gold program.json relations.json
do
  cmp "$OUT/qualification17/$file" "$OUT/qualification93/$file" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```
