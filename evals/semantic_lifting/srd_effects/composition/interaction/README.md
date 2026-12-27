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
