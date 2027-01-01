# One payment for repeated uses of a child action

[Registered goal](https://github.com/Drakosfire/DungeonOverMind/pull/965) ·
[Candidate selection](../attack_composition/README.md) ·
[Catalog](../../../catalog.csv)

Lower a bounded same-owner grant through the existing offer port. Preserve
the child program unchanged. Reuse its price outside the parent. Within
a parent the single payment must cover independent target and roll
decisions. These results establish compilation only.

### Findings

Animated Armor and Deva use different authoring shapes. A count and child
reference and a list of identical options both describe two uses. The
remaining 46 offers all compiled with the same reader and authoring
projection. Of the full 48, 26 already had quantities. Another 22 needed
reviewed counts anchored to their source positions. All already referenced
the requisite child. An empty entry in the review set requires existing
structured evidence. It cannot supply a count. Review membership is an
offline evidence check, never a runtime lookup.

The compiler requires source support, a common owner, a reviewed payment
and permission, a bounded child edge and the independently compiled child.
The parent carries its digest. Neither a copy of the damage formula nor
the child name determines eligibility. A synthetic energy cost and
five uses exercise the same compiler.

Reopening preserved the 443 earlier programs. Removing each of five
relationships and changing the quantity produced 288 refusals.
Keep the other 133 sequences held. The first implementation sorted the
input before testing reversed traversal. The final check varies authoring
order and sorts only the emitted relationships. Both runs reproduced
the first parent programs and matched one another byte for byte.
The host must preserve old release membership when these offers ship.

### Reproduce

Start with the registered [comparison inputs](../attack_composition/README.md).
Use the predecessor checkout at 3a4c6fdc for preparation, including the
original common compiler. Use this change for both trials with
DungeonOverMind at 0083d16e or later. Use fresh private output paths.

```sh
export MQI="$ZZ/pre-repeated-offers.csv"
git show 3a4c6fdc:evals/semantic_lifting/srd_effects/catalog.csv > "$MQI"
git show 3a4c6fdc:semantic_lifting/common_program.py > "$ZZ/before-repeat-compiler.py"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.repeated_offers.study "$ZZ/repeated$seed" || exit 1
  cmp "$F/repeated_offers/summary.json" "$ZZ/repeated$seed/summary.json" || exit 1
done
for file in parents.json projection.gold
do
  cmp "$ZZ/repeated17/$file" "$ZZ/repeated93/$file" || exit 1
done
```

Receipts 3c9808468c2f3999f3859821 and ad3eeab20a99dbd0cfebcf45.
No inference, live requests or changes to the installed worker.
