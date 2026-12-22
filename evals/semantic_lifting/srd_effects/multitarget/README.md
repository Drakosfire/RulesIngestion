# H4 · one simultaneous cast

**Goal.** Resolve independent recipient saves against a single frozen
Combat snapshot, share one damage roll and return a single proposal only
when life, concentration and dependent consequences are settled.

Use the [interactions environment](../interactions/README.md) with
[registration](https://github.com/Drakosfire/DungeonOverMind/pull/252).
From RulesIngestion, choose a fresh private output path.

    python -m scripts.multitarget_build "$A" "$Z" --out "$OUT"

The revision 11 graph already contains both distribution edges. The
compiler reuses Damage.lower and verifies the whole step against each
pinned program. It rejects removal of either shared-roll edge. The
single-recipient program remains a negative control. No graph edits.
