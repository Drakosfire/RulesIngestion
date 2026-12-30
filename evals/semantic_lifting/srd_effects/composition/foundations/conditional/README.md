# Conditional level-one obligations

[Existing roadmap](../../../../../../Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md) · [Single catalog](../../../catalog.csv) · [Plan](plan.json) · [Original clauses](../party/clauses.txt)

All eight conditional clauses have isolated decision and persistence examples.
Together with the [45 shared clauses](../shared/README.md) this accounts for
the 53 previously unverified shared or conditional obligations in the
[population study](../population/README.md). Keep that historical baseline.
This result covers these rules in concrete scenarios. Complete character
simulation and live Combat admission remain separate.

## Five slices

| Slice | Clauses | What passed |
| --- | --- | --- |
| [Applicability](applicability.py) | 28 | [Rebuild](fixtures.py) the twelve sheets from reviewed choices and SRD facts. The eight casters have 19 grant records. Use each grant's own ability. Reject mismatched owners, illegal targets, blocked paths, out-of-range targets and unsupported area membership. The host observes space. |
| [Admission and payment](admission.py) | 28–30 | Check trained armor, speech, hands, focus eligibility, pouch, price and consumed material, observed trigger, turn budget, free, slot and ritual routes. Continue an authorized touch into a paid cast. The 23 already constructed Action spells with just V and S share one positive exercise. |
| [Time and ownership](duration.py) | 29, 31–32, 122 | The native worker required 10 turns for Alarm, 110 as a ritual and 100 for ritual Speak with Animals. Failure to continue Magic or focus resets progress with no slot charge. Reject a repeated turn and stale prefix. Test instant Fire Bolt, timed Mage Armor and concentration on Bless. |
| [Magic Initiate](sources.py) | 38 | Brin, Lyra, Vesper and Rime each exhausted a grant and used a separate slot. Short rest restored Pact funding independently. Long rest restored the feat. A slotless Druid-list control used its free route. Level gain allowed one same-list and same-tier change without restoring payment. |
| [Light](followup.py) | 99 | Only Rowan has two Light weapons in the twelve builds. A Dagger attack opens a Handaxe follow-up even after a miss. A normal follow-up spends the Bonus Action. Nick on either attack preserves it and cannot buy a second extra attack. Positive damage modifiers drop out, negative ones stay. |

## What the replay proves

The registered comparison `h4-conditional-obligations` used seeds 17 and 93.
Receipts `74bed211df9faa0317076da5` and `59831fe5263364d4ed1687c2`
matched on [all five output hashes](expected.sha256). No inference or deployment.
The [runner](study.py) attaches authored, source-linked relationships to
a private copy of Gold, reopens it and checks the compiled program.
Removing any one of 233 required edges failed compilation. The common
compiler and RulesEngine stayed frozen. Existing native casting and attack
workers decide their own timelines and strikes before the service replay.

The [isolated Buddy fixture](https://github.com/Drakosfire/DungeonMindBuddy/blob/61c3554c/tests/application_state/test_conditional.py)
used disposable App Postgres records for a subject and companion payment
ledger. Across 230 scenarios, 238 decisions committed and reloaded,
119 steps read prior state or balances, 56 applied entity patches and 75
changed balances. The 83 write requests include unchanged balances.
Each successful step checked exact retry, stale revision refusal, typed
fields, Undo, reapply and reload. Balance changes also tested transaction
rollback. The 129 explicit holds preserved both records. All 5,842
single-input omissions held, including omissions from negative examples.
Scenarios may exercise several clauses. Never sum their per-clause counts.

## Findings and limits

* The first attempt to rebuild sheets from catalog rows failed on missing
  components. Join the Gold header by identity. Keep the catalog an index.
  The 84 spell rows span 211 class-list memberships. The 32 distinct cast
  inputs test selected prerequisites. A spell header cannot establish that
  its effects work. Among the 84, 60 remain constructed, 23 held and one
  partial. No admission changes among the 1,875 catalog records.
* Whole GP missed the one-CP weapon requirement on True Strike. Preserve
  copper, proficiency and consumption independently. A Holy Symbol worth
  500 CP survives use. Incense worth 1,000 CP is consumed by the payment
  example. This does not qualify Find Familiar. The component and duration
  readers cover the reviewed English headers and should stop on unknown
  forms. New rulesets still need their own source interpretations.
* Spending a slot, exhausting a grant and changing a selection have different
  clocks. A rested slot must not revive an expended free cast. A spell change
  must not reset a charge. Level gain, triggering events, qualification,
  actor roles and save totals are observed inputs.
* Damage is checked per occurrence with bounded DC 10–30. Zero damage
  makes no check. Dropping focus by failure, replacement, incapacity, death
  or release ends dependent recipients. Removing one recipient leaves the
  other. Resolve overlapping effects by potency then recency. Unresolved
  comparisons hold. Expiry can reveal an older effect. Recipients here
  are separate flags in one saved decision, not a multi-row live write.
* The native attack worker rejected an empty damage object on a miss.
  Omit it. Bind the continuation to the original ledger and equipment
  revision. Two distinct daggers qualify. Reusing one slot fails. The other
  seven Light types also qualified, including a Hand Crossbow with ammunition.
  All 30 other types held. Substitutions are synthetic equipment observations,
  never changes to Rowan's inventory. The native worker checks ammunition.
  The service replay carries HP and action balances, not inventory mutations.
* The proof uses trusted server fixtures. Rust native history and attack
  receipts are computed before persistence. The common consequence worker
  checks continuation against saved state. This does not expose a browser
  API, accept a client decision or claim all possible combinations.
  [Catalog generator](../../reconcile/catalog.py) field `conditional_proof`
  indexes header scope, Magic Initiate source, or a Light qualification or
  exclusion. Membership alone never promotes a spell or weapon.

## Reproduce

Use the authorized Gold and SRD files with the hashes in [plan.json](plan.json).
Set GOLD and SRD to their absolute paths. Set R, M, E and U to absolute
checkouts of RulesIngestion (82039ede), DungeonOverMind (be686994),
RulesEngine (cacd3353) and DungeonMindBuddy (61c3554c). Use an isolated
Buddy checkout with its own disposable app database, normal test dependencies
and Python 3.13. Keep generated data private. The gate writes receipts to
DungeonOverMind. A shared checkout must never run concurrent studies.

```bash
set -eu
export GOLD SRD U E DUNGEON_RESEARCH_ROOT="$M"
export PATH="$U/.venv/bin:$PATH"
export PYTHONPATH="$R:$M/Research/preflight"
work=$(mktemp -d)
export BASELINE="$work/original.csv"
export CARGO_TARGET_DIR="$work/target"
h=evals/semantic_lifting/srd_effects
proof="$R/$h/composition/foundations/conditional"
git -C "$R" show "c723c47:$h/catalog.csv" > "$BASELINE"
(cd "$E" && cargo build --locked --features controls --bin consequence-probe --bin composition-probe --bin attacks)
export PATH="$CARGO_TARGET_DIR/debug:$PATH"
export BUDDY_ATTACK_WORKER="$CARGO_TARGET_DIR/debug/attacks"
(cd "$U" && ./run app-db start)
for seed in 17 93
do
    PYTHONHASHSEED="$seed" python "$proof/study.py" "$work/$seed"
    (cd "$work/$seed" && sha256sum --check "$proof/expected.sha256")
done
diff -qr "$work/17" "$work/93"
(cd "$U" && ./run app-db down)
```

Read `scope.json` for derived actors, headers and weapon properties.
`trace.json` ties the overlay and program digests to sources and example
hashes per clause. Compare the ordered `cases.json` and `results.json`
for supplied observations, carried values, patches and balances. Inspect
`program.json` for the common executable terms. Worker requests exclude
expected results. The receipt IDs may change on repeat.

This work includes material from the System Reference Document 5.2.1
by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd.
The SRD is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
