# H4 · Recipient saves

Use DungeonOverMind 10f74099 with the [Gold-only inputs](../gold_only/README.md),
including GOLD_REFERENCE and GOLD_DIAGNOSTIC. Use the unchanged Buddy roll
bundle at b8dc8fc1359 as BB, its UI source as U, and OM/Docs/Plans/RulesGraph
as F. Use new output paths for each seed.

    PYTHONHASHSEED=17 python -m scripts.recipient "$A" "$T/control-17"
    PYTHONHASHSEED=71 python -m scripts.recipient "$A" "$T/control-71"
    cmp "$T/control-17" "$T/control-71"
    python -m mechanical_definitions.recipient_export "$A" "$F" "$BB" "$U/spells/index.json" "$T/control-17" "$T/release"

Receipts 1e375aa7f54d59babd6b734c and 4c56b875a893f3d74c94886c
agree on 42 retained hashes, one new construction and 295 remaining
holds. The older held metric describes the control. The extra partial
remains separate. The release exporter requires the same program bytes.
Hold Monster spans two pages. Retain both physical locators and verify
them against the joined header, title and first sentence before using
the header for duration. Membership only establishes a Wizard list entry.
A live caster still needs an accepted occurrence and authorized slots.

## Frozen transfer and catalog

Keep the compiler at 7287963. Switch OM to 56a1e738 after the control.
Use the same inputs above, with RECIPIENT_CONTROL pointing to control-17.

    export RECIPIENT_CONTROL="$T/control-17"
    PYTHONHASHSEED=17 python -m scripts.recipient_transfer "$A" "$T/final-17"
    PYTHONHASHSEED=71 python -m scripts.recipient_transfer "$A" "$T/final-71"
    cmp "$T/final-17" "$T/final-71"
    mkdir "$T/patches"
    cp "$F"/*.json "$T/patches/"
    cp "$F/srd-recipient-transfer.json" "$T/patches/srd-recipient.json"
    python -m mechanical_definitions.recipient_export "$A" "$T/patches" "$BB" "$U/spells/index.json" "$T/final-17" "$T/final"

Receipts 51dd6549239c6eaf1e0859db and 2306720711a2b73c89cef896
retain the 42 originals and the control hash. Hold Person adds one
program with a Humanoid constraint. Both runs report two opaque retries
and six rejections. The 339 roots split into 44 constructed, one partial
and 294 held. The transfer changes only the graph and release data,
including the digest trusted by the engine. The first graph patch
duplicated a Wizard list edge. Program equality missed it. The release
export caught it. Check both gates before promoting any future root.

A successful retry releases only its recipient. Resolve modifiers from
current state and keep the original DC. Concentration loss removes all
remaining obligations. Never derive eligibility from the combat side.
The GM supplies creature type and spatial facts where required.
