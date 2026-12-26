# H4 · Derived AC

Use the [recipient replay](../recipient/README.md) inputs with DungeonOverMind
c44774e5. Keep GOLD_DIAGNOSTIC on the original first-17 diagnostic for
reproduction. For catalog generation use the paired diagnostic instead.
Set SOURCE to the Buddy attack bundle after recipient transfer (82513c84d88).
Set Q to an empty scratch directory.

    export AC_REFERENCE="$T/final-17"
    python -m scripts.derived_ac "$A"
    PYTHONHASHSEED=17 python -m scripts.derived_ac "$A" "$Q/ac-17"
    PYTHONHASHSEED=71 python -m scripts.derived_ac "$A" "$Q/ac-71"
    cmp "$Q/ac-17" "$Q/ac-71"
    python -m mechanical_definitions.derived_ac_export "$A" "$F" "$SOURCE" "$U/spells/index.json" "$Q/ac-17" "$Q/release"

Receipts 44d3fa90f5ae686a058f1ad7 and 7ca51d3bb779931905059ea8
produced identical programs. The second run decoupled admissible numeric
fields from target range. No model calls. Both roots also compiled alone
and with opaque identities. Six deleted dependencies failed closed.
All 44 prior programs survived. 46 constructed, one partial and 292 held.

The existing Barkskin floor and willingness are usable. Shield of Faith
already linked AC but needed an owned numeric bonus. Both use the
existing class lists, typed spell abilities and finite durations.
The floor constrains the result after distinct additions. This ordering
is a reviewed reading of the two effects. Neither supplies a replacement
base formula. The two examples exercise different operators. Neither
proves admission of an unseen third spell or class.
