# H4 · Casting and persistent areas

Use the [contribution setup](../contributions/README.md) and the
[protocol](https://github.com/Drakosfire/DungeonOverMind/blob/9493616c/Research/preflight/srd-areas.md).
Private working inputs P/transfer17, its .compiled and .gold siblings,
OM, T, U and prior dependencies must match proof.json. Keep the old
probe. Build the additional probe in RulesEngine with CARGO_TARGET_DIR
set to a fresh exported directory Z followed by /target. Use cargo build
--locked --offline --features controls --bin composition-probe.
Use the exact pinned artifact for comparison. The earlier compilation-only
stage used the clock branch fd070df. The proof uses RulesEngine d547fa2
and RulesIngestion 0b54f8f. From RulesIngestion:

    ZM=evals.semantic_lifting.srd_effects.composition.areas
    python -m $ZM.study proof
    PYTHONHASHSEED=17 python -m $ZM.study proof "$Z/proof17"
    PYTHONHASHSEED=71 python -m $ZM.study proof "$Z/proof71"
    cmp "$Z/proof17" "$Z/proof71"

## Review map

* development.json adds fields only to supported claims. The area_fields
  list is a closed inventory of the reviewed owner's mechanical fields.
  Keep the original typed values and roles. Never accept a subset silently.
* study.py checks physical evidence, closure on fact deletion and unknown
  terms, opaque spell identities, prior programs and old replay traces.
  Earlier tests and independent slot eligibility probes have separate counts.
* behavior.py translates observations to the existing common action batch.
  The host supplies time, actors, exposure, distance, line of sight and rolls.
  Geometry computation, creation of world events and encounter mutation stay
  outside the evaluator. Control outcomes never enter requests.
* No spell-specific dispatch. Use activation.py for entry, areas.py for
  the signed-off field vocabulary, Rust occupancy for transition order,
  area/exposure for independent saves, and area/observe for ongoing events.

## Baseline before transfer

Both seeds produced terms 2c224fe796a727c31f0a38b11defe0f09558135e3acee12bc5493784334e76f0
and proof f03021fab4aeede4941ffb8a26ee0135e1362f6172382b071beb001d1e958047.
Proof receipts d41a35646ad8f1e83cd0ff9d and dcdfe3e90a30b462ef2cee66.
Four new controls, 11 settlements, 38 refusals, two pending or interrupted
casts and 20 timing cases. Each repeated with opaque identities.
All 44 graph adversaries failed closed. All 65 earlier outcomes held steady.
Two partials remain. Identical reports across the two seeds.

Initial harness failures exposed a tuple versus JSON array comparison
and invalid test cases retaining the positive assertions. Compare canonical
bytes and explicitly mark expected refusals. Retain the failed runs privately.
The first passing pilot 79e02c0e preceded additional boundary tests.
