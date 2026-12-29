# What a character can do

[Party sheets](sheets.md) · [Inputs](builds.py) · [Single catalog](../../../catalog.csv) · [Standard action proof](../README.md) · [Registration](https://github.com/Drakosfire/DungeonOverMind/pull/648)

**A capability needs a source, a recipient and a way to pay.** The same
ability can come from two sources, draw on different accounts or share a
single account. A sheet can display the name once if it preserves those
choices underneath.

Fern demonstrates this in the actual Gold Graph. Both `druid_druidic` and
`gnome_forest` point to `spell_speak_with_animals`. The first role is
`always_prepared_by_druidic_feature`. The other is
`forest_gnome_spell_separate_trait_resource_context`. Both permit using
Fern’s shared slots. Only the lineage supplies the additional two free
casts per long rest. A ritual is a separate time-based option. Removing
the lineage would leave the class grant. Tracking by name alone loses
this distinction. [Checks](verify.py) require both edges and the trait
allowance source.

## Evidence and limits

We chose twelve fresh characters across all twelve classes, nine species
and twelve different ancestry configurations. The same species appears
twice for elves, gnomes and goliaths. We chose the standard array, cash
options and minimal purchased gear. No magic items or prior effects.
These are synthetic research fixtures. We did not import or accept
character sheets in a World.

The scope is the chosen builds at level one. Include creation, origin,
class choices, skills, senses, passive modifiers, costs, attacks, all
ordinary choices, conditions, saves, spells, held gear, recovery and
interruptions. Each reviewed obligation groups related branches of one
rule. The evidence review includes unprepared book entries and distinct
grants of the same spell. It excludes other selections, advancement,
adventures, exhaustive environmental scenarios and combinations of every
possible incoming effect. The authored scope is reviewable. No automated
test can establish that the human inventory of obligations is exhaustive.

| Layer | Measurement | Boundary |
|---|---|---|
| Source | Checked printed lists, spell headers, background restrictions, profiles and derived values | Class and trait choices are authored. See [derivation](sheets.py) and [negative controls](controls.py). |
| Gold | 5,602 nodes reopened. 365 distinct cited nodes associated with 988 character-rule rows. 210 have a mechanics field. | A citation supports a related rule. A field may be partial. Neither count measures executability. |
| Verified joins | 12 progression and core tables, saves, hit dice, cash, proficiency, array and all 72 modifiers. Checked caster counts and both Forest Gnome Druid edges. | [Gold checks](verify.py) name exactly which columns. Other values include reviewed D&D configuration. |
| Compiler | Recompiled 12 roots, 24 forms including incidental operations, 63 provider links and 3 alternative grants. | Program bytes match Buddy. Six roots have explicit catalog limits. No change to admission. |
| RulesEngine and Buddy | Every fresh actor received the ordinary menu and one attack allowance. Dash returned 30 ft for nine and 35 ft for three. | In-process Buddy plus local Rust worker. No additional grant keys supplied. No persisted turn, sheet ingestion or live verification. |
| Catalog | Read 1,875 existing rows including 339 spells. Of 33 distinct selected spells, 28 have offline construction evidence and five are held. | Count each spell once here. No changes to catalog classifications. |
| Delivery | All 988 rows trace to an operation and a provider boundary. 186 distinct rule texts in this sample. | Zero full characters certified for live play. A component witness indicates the closest reviewed seam. It can be adjacent to missing behavior. |

The five held spells are Druidcraft, Mending, Prestidigitation, Shield
and Thaumaturgy. See the catalog for current blockers. The sample spans
temporary environmental state, repair and interruption of a provisional
hit. No credit for partial coverage.

### What the host recognizes

[Probe](probe.py) uses the installed attack and save catalogs, including
their recovery, timed, temporary and roll entries. For unambiguous
single-class candidates it checks the existing class row or asks the same
worker permission question as Combat. A real cast also needs a verified
occurrence, reference, eligibility, payment and legal target. The probe
never manufactures an accepted reading.

| Result across 64 grant occurrences | Count |
|---|---:|
| Direct class row | 11 |
| Worker qualified the class | 9 |
| Worker held the class | 6 |
| Needs independent grant evidence | 8 |
| Outside those two catalog readers | 28 |
| In the book only | 2 |

The six holds were Paladin Bless and Cure Wounds, and Druid Cure Wounds,
Healing Word, Longstrider and Poison Spray. Cure Wounds has a direct Cleric
row and passed the worker for Bard and Ranger. This isolates a permission
difference for one common payload. A miss in these two readers says
nothing about specialized routes such as Sleep. No live casts were made.

Five sheets exercise weapon mastery. The engine has an equipment mastery
provider, and the installed item handler passes `mastered=False`.
Recognition, a legal weapon attack and the optional hit consequence need
separate checks. See the exact component markers and qualifications in
[review.py](review.py). The other 14 routes also state their limits.
A receipt for an existing spell or weapon cannot establish character parity.

## What transfers between games

The [vocabulary](vocabulary.py) describes 16 candidate operations with
inputs and observable outputs. They run from binding and choice through
derived facts, permission, observation, eligibility, payment, sampling,
comparison, modification, event matching, interruption, change, expiry,
recovery and settlement. Keep authority, owner, subject, recipient,
account and occurrence distinguishable. Supply the dice, comparison
direction, timing, class lists, recharge amounts and exceptions from the
game. A round, an action and a personal pool are configuration choices.

A synthetic crew with no classes draws a token against a lower-is-better
threshold and pays from a shared scene account. Five contrast rows exercise
the descriptive vocabulary. The same validation accepts two people paying
different prices from one account and one person accessing two accounts
for the same capability. It rejects duplicate, unaffordable or unbound
prices. This is structural evidence only. No second game was executed.
The comparison does not prove sufficiency for negotiated outcomes,
simultaneous commitments or nonnumeric resource systems.

**Next test in the existing H4/H5 sequence** · Project a source-owned
grant with independent payment alternatives and recovery boundaries.
Fern supplies two grants of one action. Use Rowan’s Second Wind and
Tor’s Rage as unrelated controls for recovering one use on a short rest
and all on a long rest. Require spending once, replaying without another
debit, revoking only the issuing source, and keeping unrelated balances.
The gate should fail on missing evidence. Defer new spell-specific work.
Excluding shared rows labeled all or cast and the menu and Dash routes,
146 rows touch grants and 46 touch recovery across all twelve actors.
Those are dependency counts, not forecasts of unlocked actions.

## Replay

Use the pinned [plan](plan.json). Start from the RulesIngestion revision
containing this study. Its compiler tree comes from
`00b8969f6f2b2175160d2ef41bc6a6be57ef31a2`. Use DungeonOverMind
`6fe054b9` or its unchanged gate record, RulesEngine
`17865c9f3f1b61c5feb993a20b4cf95f042a7901`, Buddy
`69157e78b0d59789c68dde900c8f8b615dff5c95`. Use clean input trees,
Python 3.13 with the project dependencies including Buddy tests, the
locked Rust dependencies and pdftotext (26.07.0 here). Set absolute
paths RE, BU, OM, IT, SRD and OUT for engine, Buddy, coordination checkout,
prior inventory work directory, exact SRD PDF and fresh output directory.
Use the previously reviewed [inventory transfer](../../items/README.md)
file `$IT/transfer17.gold`. The original research inputs are required
locally. The plan rejects drift before the comparison. It costs no
inference calls.

```sh
set -eu
export RE BU OM IT SRD OUT
export DUNGEON_RESEARCH_ROOT="$OM"
export PYTHONPATH="$PWD:$OM/Research/preflight"
export CARGO_TARGET_DIR="$OUT/target"
export BUDDY_ATTACK_WORKER="$CARGO_TARGET_DIR/debug/attacks"
(cd "$RE" && cargo test --locked --features controls --lib &&
 cargo build --locked --features controls --bin attacks)
(cd "$BU" && PYTHONPATH="$BU:$BU/src" python -m pytest -q tests/test_standard_actions.py tests/test_action_economy.py tests/test_item_actions.py)
python -m pytest -q tests/semantic_lifting/test_ordinary.py tests/semantic_lifting/test_h4_catalog.py
here=evals/semantic_lifting/srd_effects/composition/foundations/party
for seed in 17 71
do
  PYTHONHASHSEED=$seed python "$here/compare.py" "$OUT/$seed"
  (cd "$OUT/$seed" && sha256sum -c "$OLDPWD/$here/expected.sha256")
done
diff -qr "$OUT/17" "$OUT/71"
cmp "$here/sheets.md" "$OUT/17/sheets.md"
```

The standard baseline is [control-proof.json](../control-proof.json).
The comparison gate receipts `8cb892d38427ccc8195c31be` and
`f15e22372ab193c17be8ae3e` agreed byte for byte across all eight
artifacts. Four embedded controls, 20 ingestion checks, 102 engine
tests and 50 Buddy checks passed. Read trace.csv by actor, source,
pages, obligation, operations, evidence, offline decision, component,
host screen and remaining limitation. audit.json preserves full evidence
IDs. characters.json includes all skills, defenses, inventory and leveled
payment alternatives. host.json separates each source. Other outputs
give the sheets, counts, route descriptions and synthetic contrast.
[Selected clauses](clauses.txt) and [spell payload annotations](magic.txt)
describe the sample only. All catalog decisions come from the existing CSV.

### Corrections worth preserving

- Concept labels initially left 25 rows without direct evidence. Follow
  standard array, ability modifier and proficiency concepts to the rules
  or tables that carry values. Druid spellcasting has separate scope and
  introduction nodes. Sage stores eligible scores on the root while the
  other backgrounds nest them under mechanics. Check both field locations.
- Guidance prints a singular component header. A plural-only pattern could
  borrow the next spell’s components. The replay checks its own V and S.
- Keep the host probe in an isolated import path. A local module named
  contracts shadowed Buddy’s package during initial integration.
- The raw term “held” is ambiguous. Distinguish catalog construction,
  missing class authority, unverified origin and an uninspected host path.

This work includes material from the System Reference Document 5.2.1 (“SRD 5.2.1”) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.
