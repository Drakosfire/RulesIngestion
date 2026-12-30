# Containment of the reviewed SRD release

[Original decision](../../../GOLD-TO-RULESENGINE.md) · [Input guide](../../../PRIOR-WORK.md) · [Single catalog](../../../catalog.csv) · [Receipt](summary.json)

## Scope

The original de2ab44 archive already has independent source review.
Reuse its saved ledgers and 2N claims. Keep the f262116c comparison
separate. This measures whether the current Gold projection preserves
the source inventory. It does not repeat editorial review, infer new
relationships or establish execution parity.

The 364 page records include four front-matter pages and 360 rules
pages. 7,486 page assignments reconcile to 7,483 distinct saved units.
Some units span pages. Counts of partial support, context or image
placeholders describe the original review and carry no execution credit.
All 6,404 joined units cited by the claims file retain their saved text.

## What moved

- 5,559 of 5,560 primary claim identities and all 19 indirect or host
  identities remain. The projection adds 24 identities. This gives
  5,602 graph records plus three prior controls outside this graph.
- 20,552 of 20,556 original relationships remain with exact qualifiers.
  All four missing edges involve the previous Cloudkill higher-slot node.
  Its extra die and citation are present on the save node. Reintroducing
  a second scaling instruction could apply it twice.
- 7,699 of 7,729 unique subject and support pairs remain direct.
  14 pairs now use a locator. Two attach to another subject, the
  Cloudkill save and Water Walk continuation. 14 direct PDF anchors
  have no corresponding edge. These concern Animal Friendship, Charm
  Monster, Dancing Lights, Demiplane, Heat Metal, Knock, Message, Moonbeam,
  Planar Binding and Shield. Retain their original references separately
  until reconciled. A page match alone cannot recover a binding.
- 268 existing mechanics objects changed. 254 changes are additive at the
  original field level. The [receipt](summary.json) names the remaining
  14 and the fields to review. They include continuous area effects moved
  to separate nodes, Cloudkill's damage expression and Mage Armor's
  willingness field. A structural difference is not proof of a behavioral
  regression. Do not promote a spell from this comparison.

## Review of the changed fields

This is a structural crosswalk checked against the [difference receipt](summary.json)
and existing experiments. No new execution was scored.

- [Continuous areas](../../area_composition/README.md#frozen-transfer)
  moved seven sets of values under the same effect. Black Tentacles and
  Entangle retain terrain. Blade Barrier retains cover and terrain.
  Fog Cloud retains obscurement and dispersal. Grease retains its ground
  effect and negative flammability. Silence retains the entirely-inside
  scopes of deafness and immunity. Stinking Cloud retains dispersal.
  Check the continuous owner as well as the geometry before deciding a
  source term is absent.
- [Cloud normalization](../../area_composition/transfer/graph.py) covers
  three changed Cloudkill records. The header retains 120 feet. Its area
  retains obscurement and dispersal. Its save retains the four event
  types, per-turn limit, base dice, damage type and the additional die
  above the base slot. The former higher-slot record was detached after
  its evidence and scaling moved. The four retired edges are listed in
  the receipt. Keep one growth term.
- The same conversion and [motion qualification](../../clouds/graph.py)
  cover three Incendiary Cloud records. The area retains obscurement,
  damage retains ten dice and four events, and movement retains the
  caster turn boundary and relative direction. The [prior transfer
  checks](../../clouds/README.md#cloudkill-transfer-and-findings)
  include crossings without final occupancy.
- [Ward normalization](../../context/enclosures.py) moves the willingness
  requirement on Mage Armor to the common field. The previous predicate
  must be true and the replacement must be absent before conversion.
  See the [earlier transfer](../../context/README.md).

The historical 14 PDF gaps were [repaired separately](../source_locators/README.md).
Two subjects still differ from the old support pairs. Water Walk's second
page is cited by its metadata continuation. The other is the Cloudkill
transfer above. A replaced identity is not a second capability. Check
the live consumer independently even where a prior offline replay exists.

## Reproduce

First replay the [feature boundaries](../class_features/README.md).
Use the private release directory from the input guide as RELEASES,
M at DungeonOverMind 42fe8450 and the same private OUT. Run from RulesIngestion.

```bash
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
export DUNGEON_RESEARCH_ROOT="$M" SG="$OUT/feature17/projection.gold" SI="$OUT/feature.csv"
export ARCH="$RELEASES/srd-5.2.1-rules-graph-candidate-de2ab44.zip"
export CLAIMS="$RELEASES/srd-5.2.1-source-claims-de2ab44.json"
git show 2020f11:evals/semantic_lifting/srd_effects/catalog.csv > "$SI"
d=evals/semantic_lifting/srd_effects/composition/foundations/source_scope
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/sc$seed" || exit 1
  cmp "$OUT/sc$seed/summary.json" "$d/summary.json" || exit 1
done
for name in summary diff support
do
  cmp "$OUT/sc17/$name.json" "$OUT/sc93/$name.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_source_scope.py
```

Two runs reproduced identical reports. Keep source, full difference
and locator files private. Review the original predicates, support roles
and successor relationships before restoring evidence.
