# Printed attacks

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/944) ·
[Component ownership](../components/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Identify which parts of a printed strike the common program can obtain
from the attack's own graph record. Use the existing physical markers to
check every occurrence, including shared records. Compare direct roll and
damage fields independently of concept references. Count owners as well
as attacks. Preserve qualifiers and holds. No source text enters runtime.

### Findings

All 336 roots, 1,332 supporting records and 1,336 physical occurrences
agreed with the earlier audit. 429 entries on 328 monsters and five
embedded creatures have explicit attack notation. All are in Actions.
The other 907 headings include Multiattack, reactions and dependent
effects. They can refer to strikes without defining another attack roll.
The screen found 421 direct notation links. Using those links as the
population would miss eight printed attacks.

| Printed shape | Lines | First dependency |
| --- | ---: | --- |
| One ordinary damage expression | 175 | Owned attack and target terms |
| Two ordinary damage expressions | 96 | Two typed pools on the same hit |
| Other contexts | 158 | Review qualifiers, scaling and independent consequences |

These are conservative typography checks. Printed single expressions
cover 154 owners, with 121 melee dice, 14 melee fixed values, 27 ranged
dice and 13 attacks with both modes. The two-part sample covers 92
owners, with 90 melee and six ranged entries. The owner counts overlap.
Of all 429 lines, 360 are melee, 48 ranged and 21 allow either. The
first damage expression has dice in 402, a fixed value in 21 and a form
outside this screen in six. Five of the six use derived inputs and one
begins with a condition.

Only 13 direct attack bonuses, 29 initial damage objects and 21 distance
groups matched the printed values under this field contract. Nine
matched bonus and damage together. Eight of those have a single simple
expression. Six also matched distance. They include both Skeleton attacks,
two crossbows on different owners, a spear and a slam. A match means
numeric agreement, with mode interpreted from the source. Grant, delivery
mode, target, defenses, range policy, payment, critical behavior and
the actor's other obligations still need proof.

Use the Skeleton as the first control. Project independent strike terms
from owned facts, add explicit Gold relationships for missing semantics
and reuse the common attack and allocation paths. Test the remaining
simple lines before adding a second pool. Do not import a player's
proficiency, ability modifier or equipment debit from a weapon name.
Keep the harder forms visible. A hammer with matching numeric fields
also pushes. The Stirge's stored damage belongs to a later event.

### Reading the catalog

The existing related_capability cell names the occurrence, source mode,
first damage form, context, notation edge and three comparisons. A
missing direct field may be expressed elsewhere with another shape or
key. Shared means the record has multiple printed labels. Review means
the comparison is inconclusive. Other_event excludes an independently
timed damage term. The fields are measured separately. No comparison
changes execution status. The [receipt](summary.json) groups source
coordinates to reproduce those cells. It contains no rules text.

### Corrections and replay

Receipt 840c583de051dfabc5ce18df sorted by raw vertical coordinate.
An italic label could precede its regular value on the same line.
Grouping one-point offsets and comparing left to right recovered one
bonus and 23 first damage forms. Receipt 0e73e99564653a4311df8250
also separated later damage. A period in its own span hid one simple
line. Removing that leading separator and distinguishing two explicit
pools gave the final partition. Preserve the original receipts.

Use RulesIngestion e357f490 for the input catalog. Reuse the
[preceding Gold projection](../rank_item_modifiers/README.md) in
PWDATA and the same pinned PDF in SRD. Set R, E and FCR to the respective
RulesIngestion, RulesEngine and Buddy checkouts, M to DungeonOverMind
with registration 1a40cdec. Use the existing gate and semantic graph
Python paths with PyMuPDF. Use a fresh private Projects directory ZZ.

```sh
export F=evals/semantic_lifting/srd_effects/composition/foundations
export PBENGINE=6a98b27925b3fed5f653fdfda6cbdd074210bbbd
export AMBUD=108c0872d5af0d55d73eb0918060a65d344f16a8
export AMI="$ZZ/before-printed-attacks.csv" DUNGEON_RESEARCH_ROOT="$M"
git show e357f490:evals/semantic_lifting/srd_effects/catalog.csv > "$AMI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.printed_attacks.study "$ZZ/printedC$seed" || exit 1
  cmp "$ZZ/printedC$seed/summary.json" "$F/printed_attacks/summary.json" || exit 1
done
```

Receipts 7df5ffbfd104b569d865a52b and 84c2ac7a38d164c9d644820d
reproduced every segment, classification and summary byte for byte
with reversed traversal. Public tests require no private source.
