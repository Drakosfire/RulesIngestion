# H4 · Interaction, detection and perception

[Single catalog](../../catalog.csv) · [Baseline](../linked/README.md#final-convergence) · [Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-interaction-wards.md)

**116 complete, two partial and 221 held** across 339 spells, up from
97 complete. Six development controls and **13 Gold-only transfers**
qualified. The 44 initial candidates account for all 19 gains. The
other 196 holds remained held. See [final convergence](#final-convergence).

| Family | Complete among initial candidates | Gold only | Still held |
|---|---:|---:|---:|
| Wards | 4 of 16 | 2 | 12 |
| Detection | 9 of 15 | 7 | 6 |
| Illusions | 6 of 13 | 3 plus 1 at convergence | 7 |

## Boundary result

97 → 101 complete, two partial and 236 held. Wall of Force and Tiny Hut
passed the controls. Of 238 remaining holds, **Antilife Shell and Globe
of Invulnerability** transferred through Gold only. The filters and cases
were anticipated. This measures reuse under fixed consumers.

Moving areas handled observed crossings, lighting handled observers and
the common factory handled ritual versus extended casts. None could
separate a permissible target from a barred consequence. Reuse those
time and activation terms. Bind each exclusion to its own channel,
direction, qualifying level or exempt subject. A denial wins even when
a second source allows passage. A reported forced crossing can release
the moving source. A rejected attempt cannot. Two independent suppressors
must both clear. An elapsed source cannot return after suppression.

The host supplies authorized observations of paths, distances, creature
types, forced crossings, panel continuity, intersections and original
membership. Keep the original membership separate from current position.
Placement produces proposed displacements and interior properties.
An invalid fit is a paid spell failure. Missing evidence is an atomic
hold. The host declares a destructive property on an impact. No rules
look up the striking spell by name. Adjudicate physical delivery separately
from targeting. The engine does not trace geometry or mutate the World.

Failures matter. First control a3c852b7af30a8cc0907e6f8 stopped in
5.58 seconds. A bounded dice helper rejected 120 feet. Validate distances
in their own units. Re-register after a correction. Remaining wards need
other relationships including stored payloads, selectable channels,
section durability, repeated daily casts and planar escape rolls.
A refusal on a native owner identifies the first missing binding only.

| Arm | Receipts for 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---:|---|
| Wards | a6d680f28b7f6c9b9d91f054 / 7a1d7d78963b081462f0451f | 7.75 / 8.88 | 526360 | c741c037 |
| Transfer | 26b7d670d49679a0a5293f1a / bebbf2c375ebe434762b59ba | 7.84 / 7.75 | 529844 | 57c8a2d9 |

## Private reproduction

Begin with the [paired growth outputs and prior environment](../linked/README.md#reproduce-the-final-pair).
Keep R unchanged. Export WARD as a private interaction directory beside R.
Use each phase's original revisions with its plans, saved compiler inputs
and registered DungeonOverMind catalog. Different builds require a new
registration. From RulesEngine, build the controls binary in WARD.
From RulesIngestion, preflight then run each stage in sequence.

    CARGO_TARGET_DIR="$WARD/target" cargo build --offline --locked --features controls --bin composition-probe

    PA=evals.semantic_lifting.srd_effects.composition.interaction
    for stage in wards wards-transfer
    do
        python -m "$PA.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$PA.study" "$stage" "$WARD/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$WARD/${stage}17$ext" "$WARD/${stage}71$ext"
        done
    done

Protect all earlier proof bytes. Compare every new action under original
and opaque identities. Re-run the saved ordinary and negative fixtures,
including the original 313 cases and 278 mutations. The ward transfer
adds the cumulative linked suites of 84 positive cases, 156 refusals
and 261 mutations. Every stage includes the 339-root decision. The
program count includes restricted Sunburst. No inference or H5.

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Use RulesIngestion 4beedaa, RulesEngine 7eb7453 and DungeonOverMind
1782a938 for the ward pair. For catalog refresh, use the
[existing renderer](../linked/README.md#refresh-the-shared-catalog) with
the new private interaction directory alongside linked. The renderer
checks both reports against the public receipts and reads the last Gold
projection. The newest interaction stop is in basis. Intermediate
receipts retain the full field lists. Consult remaining for the
independent source obligations.

## Detection result

101 → 110 complete, two partial, 227 held. Detect Magic and Locate
Object qualified. Seven of 234 held spells transferred under the same
compiler, Rust binary, examples and harness. The earlier sight and ward
rules alone could not determine the fields to return. The existing Gold
relationship source_placed_material_barrier did supply thickness and
form directly from a shared concept. Keep any-thickness lead separate.

* Detect Evil and Good and Detect Poison and Disease project a location.
  Only the latter also returns kind. Detect Magic separates a presence
  bit from a paid inspection of visible bearers and spell creation.
* Find Traps discloses general danger without a position. Locate Animals
  or Plants returns distance and direction. Locate Object can return
  motion instead. All use complete, authorized observation sets.
  Missing data, stale grants or unresolved nearest ties fail closed.
* Arcane Eye checks a sensor origin, darkness, aperture and movement cost.
  See Invisibility admits Invisible subjects and renders Ethereal ones.
  Nondetection protects eligible subjects with a paid material.
  A ward blocked an external detection, suppression allowed it, then
  restoration blocked it again. Compare the **answer** field only for
  observer presentation. Traces and source state are privileged.
* Locate Creature's sighting scope is explicitly ambiguous. Hold until
  the evidence settles it. Separate the final answer from the host
  observations and from the evidence a future ruling will need.

First comparison f57d9c80b0a2261dc06e1eb8 stopped after 5.51 seconds.
New consumers could see qualified field inventories on earlier held
owners outside the controls. Authorize the reviewed semantic role on
the graph edit for the tested population. This keeps earlier native
facts available without counting them in the wrong comparison.
The rerun retained all 102 records and used the same 339 identities.

| Arm | Receipts for 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---:|---|
| Detection | 269bd808b245eb7a53c79909 / d78ecef6fbcd7c609e44a2ca | 7.99 / 7.64 | 530924 | 4f85403d |
| Transfer | 223db85a09128ea14b284d05 / 7d81f7cb6275dab37c3068fa | 8.12 / 7.96 | 534148 | ef7af6c8 |

Use the same loop with detection and detection-transfer at the phase
revisions. Preserve the two ward runs. Both seeds reproduced all artifact
bytes and 637 requests plus 607 graph mutation refusals.

Detection replay revisions are RulesIngestion 812d688, RulesEngine
bccd120 and DungeonOverMind 6d39cc05. Use each phase's own study code
when checking its pins.

## Appearance result

110 → 115 complete, two partial, 222 held. Minor Illusion and Silent
Image qualified. Three of 225 transfer candidates qualified under the
same consumers. Disguise Self separates a physical mismatch from proving
a disguise. Hallucinatory Terrain leaves physical material alone. Major
Image combines sensory channels, movement, observer-specific discovery
and an upcast that removes the concentration limit. The host supplies
sensory reach and the actual authorized view, including a possible null.
A view is a projection to the particular observer. Do not treat the
privileged source state as an answer or a new DungeonMind assertion.

The same source can be faint to one observer and convincing to another.
The discovery key needs both identities. Physical interaction, a paid
Study check against the caster's DC and sensory bypass have distinct
outcomes. A bypass does not spend an action or permanently record
discovery. An illusion cannot introduce a damage command through a
presentation. A channel outside its grant fails closed.

Run illusions and illusions-transfer using the earlier loop, exporting
PAGES as the saved SRD 5.2.1 Stage B page directory. Both phases pin
the original renders, unit files and binding manifest. The final
comparison alone applies those bindings. The first control attempt
055dc05e30f1c6a21db417b6 stopped after 7.61 seconds. An empty slot ledger
is lawful for a cantrip. Test loss of the action instead. Re-register
the revised fixtures. Keep semantic roles independent from replay labels.

| Arm | Receipts for 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---:|---|
| Illusions | 81aa86748c50f769b2618d8b / ac7478cf8a1e9d2195fcdac9 | 8.01 / 7.94 | 535516 | dfbb3eaa |
| Transfer | a16e31077ea6e4ecc66a98ca / 60b6d0a9e824d798104f87ba | 8.49 / 8.74 | 539460 | 858d90b8 |

Both seeds reproduced all three artifact types, 695 cases and 686
mutation refusals. The split header remains unsupported in this pair.

Replay the appearance pair at RulesIngestion 654444c, RulesEngine
e00d78f and DungeonOverMind a24ea8d7.

## Final convergence

Of all 222 remaining holds, only Arcanist’s Magic Aura transferred.
The common program already covered the apparent property. The casting
header spanned two pages. The saved first unit on the second page
has no heading. Verify both page images, evidence files, identities,
normalized anchor digests, adjacency, owner and typed properties.
Keep both original anchors as locators. Add four verified evidence
units. No rule follows from a page break alone.

* A Tiny Hut denied Detect Magic across its boundary. Suppression
  admitted the query, returning apparent Abjuration. Restoration
  denied it again. Separately, suppressing the magical appearance
  exposed the original Evocation and restoring it restored Abjuration.
* A creature mask affected both detection and movement through an
  Antilife Shell without editing creature type. A competing school
  lacked a precedence ruling and the entire request was refused.
  Ordinary expiry and the host-attested 30-day outcome diverged.
* Silent Image still disclosed the underlying stone to one observer
  while another saw a door. Discovery stays local to the source and
  observer. Compose permissions, disclosure and perception separately
  over authorized observations. Never write these views to the world.

Keep the remaining 25 family holds explicit in the single catalog.
Examples include unresolved familiarity for Locate Creature, unsupported
appearance evidence for Seeming and the coupled entry and damage rules
of Forbiddance. The 196 other spells got another full compile attempt.
A rejection here establishes the current blocker. It cannot prove
an alternative graph encoding is impossible. The transfer fixtures
were anticipated. This measures deterministic reuse, without testing
automatic discovery or live Combat.

### Failed attempts and reproduction

The occupied output path stopped 3023d7ffe291a828573f81da. Use fresh
paths. Run b05cb02cab49f5e9dae070e9 treated an anchor as readable
evidence. Preserve it with located_by as in the original physical adapter.
Run 3ef2c61bf7bac0c7d78ba76e hit the old all-root timing assertion.
The earlier timing oracle includes the missing header as a negative.
Replay it against its original evidence with the current probe and rows.
Separately compare timing on all 339 roots. Require exactly one revision
from unsupported to the activation in the promoted program, identified
by the verified physical owner. Preserve every earlier program and proof.

Repeat the appearance steps under the continuation protocol with
the original detection-transfer parent. Export PAGES to the private
ingestion/SRD-5.2.1-mark3/SRD_CC_v5.2.1 directory. In the loop above
use illusions, illusions-transfer and convergence in that order.
Keep the same private paths and frozen Rust binary. Use a fresh WARD
output location for each independent reproduction with the prior inputs
available. The first two pairs reproduced the original reports, Gold and
compiled bytes exactly. The last pair reproduced 117 records including
restricted Sunburst, 711 requests and 701 graph mutation refusals.
Hideous Laughter remains partial. Seven new cases settled, nine failed
closed. Re-label every action and replay again. The graph digest and
per-program trace digests are in [the final receipt](convergence-receipt.json).

| Arm | Receipts for 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---:|---|
| Illusions | 7b42b9188a82fd7a39429f9f / a0c5b911704abb8526dc968f | 8.39 / 8.18 | 535152 | dfbb3eaa |
| Transfer | d40840101a87c79d27c980e1 / 2221d9887f7a2c64e0d21a07 | 8.08 / 8.25 | 538140 | 858d90b8 |
| Convergence | 3440178caceef33d1cf68fb9 / 56ae0453bc3aee39ab175234 | 11.34 / 10.88 | 595108 | c055e6fa |

Final replay revisions are RulesIngestion 5acc25b5, RulesEngine e00d78f
and DungeonOverMind da9f78f3. Refresh the single catalog with the paired
compiled files as well as the paired receipts. The recovered activation
comes from the program verified against its proof. The historical
snapshot alone would retain a missing timing result for a complete action.
