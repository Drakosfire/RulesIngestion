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
