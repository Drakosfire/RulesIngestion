# SL11 · One spell can have two independent casting sources

[Goal and replay](SL11.md) · [Implementation](https://github.com/Drakosfire/RulesIngestion/pull/91) · [SL10](SL10-results.md)

SL10 replayed the authored Mira control. SL11 reconstructed its four
casting outcomes from saved automatic SRD 5.2.1 evidence, native tables
and submitted sheet choices. No inference calls or reviewed rule nodes
were needed. This is an exposed development set.

| Mira case | Invalid preparation | Feat | Sleep options |
|---|---|---|---|
| Submitted | Sleep outside book | Incomplete | None |
| Feat only | Sleep outside book | Complete | WIS 11 |
| Preparation repaired with Shield | None | Complete | WIS 11 |
| Both sources | None | Complete | INT 13 and WIS 11 |

## How to recover the result

* Find the Wizard level-one list row for eligibility. Check the six
  book entries (078.08–09). Join the four-spell book requirement
  (078.15) to progression (078.16–17) by the shared native candidate
  `#/texts/1875@0`. The Wizard Features row confirms four prepared,
  two first-level slots and proficiency +2. The player chooses what
  goes into the book and what is prepared.
* Sage 083.18 supplies Magic Initiate and its list. Check the two
  cantrips and ability against 087.14–15. Check the always-prepared
  selection on the same list (087.17–19) and the independent count
  rule (104.17). The feat can grant Sleep even when the book omits it.
* Wizard uses 078.22 for INT. The feat uses the player's WIS choice.
  Scores 17 and 12 give +3 and +1 (006.08 and 006.06). The save DC
  formula (023.00 and 106.29) yields 8 + 2 + 3 and 8 + 2 + 1.
  Keep both grants even if an ability change makes their DCs equal.

## Checks and limits

Withdrawal and conflicting evidence at each of 21 distinct consulted
keys held every dependent route and preserved unrelated routes exactly.
Three other checks passed. Mage Armor worked through both routes,
switching the feat to INT affected only its route, and a listed book
entry without preparation or a feat yielded no option. The last check
tests book membership alone. It does not test every possible list entry.

These 45 checks exercise composition after parsing. The English patterns,
ability abbreviations, starting profile, count validation and arithmetic
are authored. The graph supplies evidence. This does not demonstrate
automatic discovery of arbitrary rules, completeness of the sheet,
remaining slots, free uses, rest recovery or effect execution. Mage Armor
is another selection on the same list. Test a different grant structure
before widening the profile.

For Players preserve book, preparation and grant choices independently.
For Combat resolve a selected grant with its own DC. Never collapse
options by spell name or infer a spend from this result. No deployment,
graph admission or live mutation.

101 semantic lifting tests passed. Private receipts
`be08521846f0c482299bf05f` and `1345a416bd496983c3de1b58`
produced byte-identical reports with SHA-256
`fd737b6516e5b8e6237483407ab89f28bf2f75760386998fd948404d5c1ba672`.
