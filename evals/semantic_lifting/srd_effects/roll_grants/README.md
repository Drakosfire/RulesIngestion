# H4 · Persistent roll contributions

Use DungeonOverMind #432 (2ca7010c), the same revision 5 native.zip and
M32, REF, K, U and B as [sense grants](../sense_grants/README.md). Point
SIGHT at Buddy's sight factory and catalog before this change (Buddy
9afa9007f47, apps/live_control_server/services/attack_bundle). From the
locked RulesIngestion environment run with private, new output paths.

    export DUNGEON_RESEARCH_ROOT="$OM"
    python -m scripts.roll_grants "$A"
    PYTHONHASHSEED=17 python -m scripts.roll_grants "$A" "$FIRST"
    PYTHONHASHSEED=71 python -m scripts.roll_grants "$A" "$SECOND"
    cmp "$FIRST" "$SECOND"

Receipts 1e4c9d51f3b953dee3031969 and a11ef64bbf7c64c25caef15b produced
781fd5ed5ea9489d95533fa563da6a68df6a11ee72e489f389d7526b31367f63.
Both checked 339 roots, 40 unchanged constructions, two new routes on
both lineages, opaque spell and rule IDs and 41 rejection cases. Total
42 constructed, one previous partial (Hideous Laughter), 296 held.
The partial classification comes from the pinned prior projection.
The 39 installed actions still require separate live admission work.

The first comparison changed all ten attack proofs. Their compiler reads
every outgoing concept link on a modifier when checking its spell owner.
Put recipient activation on the cast root, leaving the modifier’s outgoing
links untouched. Preserve full hashes. A second hold exposed two legitimate
header layouts. Bind either one complete header or all four individual
fields to that same root, with exact source hashes. Do not concatenate
arbitrary adjacent fragments.

The existing d20 roles give sign and scope. Activation determines whether
the target must first fail a save. The acquisition save is independent
of later modified rolls. Carry the visible-target restriction and the
nonconsumed 5 GP minimum separately. Known controls only. This proof
covers the shared Cleric list, signed d4s and concentration. Other class
grants and roll types require independent qualification.

The price alone cannot establish consumption. Include the general material
rule on page 105 in the proof and reject missing policy evidence.

### Release replay

    python -m mechanical_definitions.roll_export "$A" "$OM/Docs/Plans/RulesGraph" "$SIGHT" "$U/spells/index.json" "$OUT"

Use an absent output directory. Compare the first 30 decision routes to
the parent, then hash each audit route as canonical JSON and compare to
the corresponding catalog program. Run with both seeds above. The two
outputs must match byte for byte. The separate catalog preserves earlier
permission pins. This reaches 32 factory routes. Review the worker limit
before adding more. An exported route alone confers no actor permission.
