# H4 · Generic mechanical composition

Use DungeonOverMind #455 and #456, RulesEngine #56 at 4420385 and the
unchanged native revision 5 archive. Scope, source review and exclusions
are in Research/preflight/srd-composition.md and Docs/Plans/RulesGraph/
srd-composition.md. Use the saved [AC replay](../derived_ac/README.md)
as BASE. Set DUNGEON_RESEARCH_ROOT to DungeonOverMind, BB to the existing
Buddy attack_bundle containing allocation.json, subscriptions.json and
life.json and COMPOSE_BIN to the controls-only composition-probe binary.
Use a new private directory OUT. No inference or network is used.

    python -m scripts.composition_study "$A" "$BASE"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.composition_study "$A" "$BASE" "$OUT/check-$seed"
    done
    cmp "$OUT/check-17" "$OUT/check-71"

## Control evidence

Python projects verified native graph members with revision 34 reaction
relationships and the reviewed control overlay. The gated runner checks
the prior portfolio against all 339 identities. The prior route hashes
are carried from the pinned AC control, not recomputed by this path.
Keep all generated artifacts private. The compiler returns a typed program
and evidence dependencies. No fixture is used to select operations.
The evaluator only sees executable terms and supplied facts.
See semantic_lifting/compose.py for the accepted combinations,
scripts/composition_study.py for negative and opaque checks, and
scripts/compose_cases.py for the decision and replay assertions.
Run python -m pytest tests/semantic_lifting/test_compose.py.

First receipt 9091819946e60c3465bf402f passed 28 negatives. Review found
an unnecessary coupling between burst targeting and dice shape. The
second run d3b59a9129a4f69267c2815e separated the fields and checked six
additional owner omissions. Final seeds 070adc6bc40c8a9443d0f0b4 and
39381ccf8eaf9195c5a35e4e agree byte for byte on the portfolio and
programs. Both passed 34 negatives, five opaque programs and 42 replay
checks including the reaction prompt. Each batch ran twice with identical
output. Zero provider calls. The controls are the development set.

* A Stable transition can call life reset directly. It is neither a
  healing grant nor a synthetic successful check. Distances need a
  separate domain from dice quantities (120 feet at level 17).
* An attack miss skips its own damage only. The subsequent save can
  still include the primary and neighbors. The caller supplies qualified
  membership, attack bonus, effective AC, save totals and dice.
* The Invisible glossary rule supplies benefits. The touched recipient
  and concentration holder are different roles. Joined duration headers
  can share a source unit with the first sentence of the effect.
* Both ward clauses share one active source. A replacement is proposed
  before downstream drop or instant death. The host owns commit and
  supplies priority when replacements compete.
* Reaction eligibility is a question. A revision-bound answer proposes
  one slot and reaction debit. The host retains the event receipt across
  requests, marks it consumed and owns downstream consequences.

These are deterministic offline proposals on supplied actor facts and
ordered events. No initiative scheduler, H5 catalog or live admission.
The compiler still supports a bounded vocabulary. Freeze before measuring
the 36 remaining candidates. Missing evidence and unrepresented riders
must remain visible, even when a simpler operation can be constructed.
