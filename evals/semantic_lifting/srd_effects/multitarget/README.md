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

## Reproduction and review

Use Buddy 5be888c0127, DungeonOverMind 93ced7ec, RulesIngestion #124
plus this replay and [RulesEngine evaluator](https://github.com/Drakosfire/RulesEngine/commit/bd7863b).
Keep the two private archives local. Export the variables from the
interactions setup above, including BP, B, OM, RE and CARGO_TARGET_DIR.

    (cd "$RE" && cargo build --locked --offline --features controls --release --bins)
    python -m scripts.multitarget_build "$A" "$Z"
    python -m scripts.multitarget_build "$A" "$Z" --out "$SCRATCH/batch-score" --score

The gated run reconstructs revision 11, verifies three action bindings
and two distribution omissions, then scores the same two pinned Buddy
projections. The operator reads no expected outcomes. Review
scripts/multitarget_replay.py for boundary perturbations and assertions.

| Check | SHA-256 |
|---|---|
| Two projections | 1325a5b4106c9f546cd5cc8d2e02565103040783e05840c2dee90cda1a164b5d |
| Compiled policy | b16b55b1860d709d5cd8431de70d636a66b5a0264051e587cc5d423ed5ea090d |
| Ordered responses | 4c59305276d0ec1498ce135a766a404018c1fc45019ee67391bb6ffb45fc2ae4 |

## Findings

Thirty valid responses include partial requests, holds, retries and
settled alternatives. Nineteen invalid requests were rejected. Each
spell used five recipients. Faces were supplied once per event.

| Observation | Acid Splash | Circle of Death |
|---|---:|---:|
| Shared pool | 11 | 35 |
| Total 15 meets DC 15 | 0 | 17 |
| Failure with matching resistance | 5 | 17 |
| Failure on each concentrating history owner | 11 | 35 |
| Each owner's concentration DC | 10 | 17 |
| Remaining target at 5 HP | Incapacitated | Incapacitated |

* Preserve the original snapshot for all initial saves. One recipient
  got the newer Bless. Another retained the older cast on the same tick.
  Haste and Restrained canceled for Dexterity and neither contributed to
  Constitution. The holder dropping to zero never revised an initial save.
* In a boundary variation the older Bless returned for a later concentration
  roll after the newer holder dropped. A second variation put the older
  holder's own check in doubt. Hold the event before collecting conflicting
  replies. A sorted actor ID is not a rule for timing.
* Passing both checks woke the damaged Sleep recipient while preserving
  an external grant and the untouched recipient. Hideous Laughter then
  requested a Wisdom repeat with advantage. Failing both checks canceled
  both parents and the unnecessary repeat. A stale repeat was refused.
* Reversing target and answer arrival order preserved the result. A retry
  before settlement reproduced the same request. Replaying the committed
  ledger, moving a reply between holders, changing the revision, and
  sending Inflict Wounds to multiple targets were rejected.
* Earlier damage, allocation, concentration, life, Sleep, Laughter,
  applicability and interaction replays remained green. The interaction
  response digest matched the original run.

## Boundary

These are synthetic controls. The trusted caller qualifies targets and
provides DCs, bonuses, active identities, ranks and prior histories.
The existing Combat projection carries memberships but does not supply
complete executable histories. The replay supplies those separately and
checks action, owner, recipient set and time. The host would still have
to persist the proposed ledger, HP, effect frames and ended IDs together.
No live cast, automatic target selection, spending or rollout. The
maintenance-first scheduling barrier is an offline design choice. A
timing hold needs adjudication and a fresh request. No general rules
for arbitrary simultaneous conflicts were inferred.
