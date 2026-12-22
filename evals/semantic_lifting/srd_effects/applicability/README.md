# H4 · applicability from Combat snapshots

[Plan](plan.json) · [Revision 10](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/Plans/RulesGraph/srd-applicability.md)

Use the [death environment](../death/README.md), exporting B for Buddy
and BP for the absolute path to its locked Python with test dependencies.
The builder pins the Buddy adapter and synthetic record factory separately
from the frozen record schemas. It reconstructs the unchanged revision 9
policies, checks the successor and requires every new edge and the prior
exception relationship. The compiler receives no cases.

```sh
python -m scripts.applicability_build "$ARCHIVE" "$FIXTURES"
python -m scripts.applicability_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/applicability"
```

## What passed

**One interpreter selected defenses and a feature exception.** Revision 9
accepted already selected defenses. Revision 10 takes candidate sources
and checks which ones match. Five selectors use 13 comparison and
membership tests with 22 joined evidence units. The compiler follows the
existing allocation, spell ownership, concentration and exception edges.
Removing each new binding or the original exception stopped construction.

| Actor facts and event | Observed decision |
| --- | --- |
| Acid Splash at character level 5, shared 5 + 6, failed saves | Confirmed absence took 11, protected recipient took 5, innate immunity took 0 |
| Innate immunity from a saved statblock | Lowercase damage type matched the program key. The source digest survived. |
| Second resistance from a GM adjustment | Both sources matched. Applied resistance once for 5. |
| Choice was Fire or the ward had ended | Took 11. Other actors never inherited the ward. |
| Successful save | No damage. No defense coverage question or damage check needed. |
| Holder has Relentless Hunter and maintains Hunter’s Mark | Still takes 11. No damage-break request. |
| Same feature with Sleep, missing feature, or feature on another actor | Ordinary DC 10 Constitution check |
| 10 of 30 HP or 5 of 5 HP before that hit | Incapacitated or dead respectively. Both produce an end decision. |
| Unknown defenses, unknown feature coverage, unbound effect, missing or invalid choice, qualifier or bypass | Identified the missing fact. Withheld the whole proposal. |

## What we learned

1. **Ownership is a predicate.** A spell source, its recipients and its
   parent effect are different identities. Inspect only the recipient's
   defense sources and only the holder's feature list. Reversing target
   order and using identical display names left the result intact.
2. **Absence needs evidence.** A sheet pin establishes identity. It
   cannot certify every feature. The adapter defaults coverage to unknown
   and requires a review bound to the saved record. Unrelated targets
   and successful saves avoid irrelevant requests. A display name never
   selects a rule. The statblock reader preserves opaque qualifiers and
   bypasses and tolerates nullable optional lists. Resolve elapsed branches
   in Combat before projecting them.
3. **Keep cause separate from consequence.** Relentless Hunter already
   pointed at the damage rule, not the terminal interruption rule.
   Reusing the actor life result prevents that exception from defeating
   Incapacitated or death. Suppressing the damage-break request here
   does not establish whether other roll triggers should fire.
4. **The proof ends at the decision.** These are synthetic saved Combat
   records with reviewed feature and effect bindings, choices and coverage.
   The fixture uses a generic manual tracker and a separately reviewed
   SRD ruleset. It does not infer features from levels or text, validate
   a legal cast or geometry, or apply or persist a spell. Expiry means
   the current snapshot no longer has the effect. The host still owns
   event order and applying the end or check to the right live frame.
   No inventory, new UI, graph publication or automatic ingestion.

## Reproduce and compare

Use the corresponding Buddy adapter, RulesEngine controls and revision
10 patch. The scorer reads only the snapshots already measured by the
gate. Use fresh local private output directories.

```sh
(cd "$RE" && cargo build --locked --release --features controls)
python -m scripts.applicability_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/score" --score
```

* Revision 10 7afd9bc07b3eb53e9461da7b07096f912cf6ce3ad31078eccad98c0049b8169d.
  Policy d7c1b0d2d86260f9f71157661d8f99d2e117093bd2b8236c134df824827fc9d6.
* First receipt 97f6b6056ba77117ceb7a925 covered 15 projections, 19
  evaluations and six rejections. Added wrong-holder and unbound-effect
  records, reversed targets and a rehashed policy rejection without
  changing the selectors. Final receipts 8571b93bf5967f9b81f9feb1 and
  27024f0d64bae130e0d7cb76 produced byte-identical policies and the same
  22 evaluations on 17 projections plus seven rejections. Result digest
  b92adc1df95756de7967b193271d4e8cafd458f9ac0c30ebfbd203a1b9cecb8a.
  Local rebuild and score took 3.101 and 2.945 seconds excluding Rust
  compilation. No inference calls. This does not measure in-play latency.
* Retained death digest 16e78741 and concentration digest 228e06b4,
  15 spell damage examples, 14 allocation projections, three integrated
  casts, 14 Sleep histories under both identities and seven Laughter
  histories. Passed 147 semantic tests, seven adapter tests, 14 Rust
  controls and three default tests. The first adapter test run exposed
  a missing initiative field in a synthetic sheet pin. Independent review
  found nullable interaction fields and elapsed branches before scoring.
  Both received regression tests.
