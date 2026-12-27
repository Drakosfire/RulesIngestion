# H4 · Interaction, detection and perception

[Single catalog](../../catalog.csv) · [Baseline](../linked/README.md#final-convergence) · [Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-interaction-wards.md)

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
