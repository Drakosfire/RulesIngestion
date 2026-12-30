# Alternatives under the same feature heading

The [earlier schedule](../rank_branches/README.md) correctly locates
all supporting records. That does not award every child. Gold already
identifies the choices and later prerequisites. No new Gold file,
membership list or hand-authored grant is needed.

The compiler reads pick_count and options within the witnessed
occurrence. A reference in requires_choice binds a later record to
one of those exact identities. A descriptive uses_concept edge alone
is insufficient. Some links point only from child to parent, and two
upgrades have no reverse concept link to their original option.
Subheadings provide display names only. Potent Spellcasting has two
owners, so matching its name would lose identity.

## What transferred

Two Cleric decisions supplied the development cases. With that
compiler frozen, two Druid decisions used the same lowering. All
eight options and four prerequisites matched the printed material
on pages 37–38 and 42–43. One upgrade occurs at 14 and the other at
15. Preserve both local clocks. A synthetic crew also selects two of
three routes. 36 corruptions of the real choices failed. The prior
progression and collection programs and 174 action bodies survived.

The denominators cover the entire pick_count plus options shape among
earned headings. Hunter has two other lists using choice_count and
replace_events. Hold those until both rest windows can be enforced.
Boolean requires_choice fields on other material are unrelated.
No selection, skill increase, training, extra cantrip, attack effect
or damage benefit is implied by this structural comparison. The next
check must qualify observations and upgrades in the actual worker
before crediting the sixteen supporting catalog rows.

## Reproduce

Follow [the prior comparison](../rank_observed_collections/README.md#reproduce).
Then use DungeonOverMind 0941dfb7, RulesEngine 522efef and the same
graph and evidence inputs. Start in RulesIngestion with full history.

```bash
export FCOI="$OUT/observations-index.csv"
git show 8c1bd17:evals/semantic_lifting/srd_effects/catalog.csv > "$FCOI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_alternatives
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_alternatives.study "$OUT/alternatives$seed" || exit 1
  cmp "$OUT/alternatives$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/alternatives17/program.json" "$OUT/alternatives93/program.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 84bc8ebbaaeaa5b1f3b26621 and 79fc594eff453ce98ec01b76
matched on the program, printed comparison and summary.
