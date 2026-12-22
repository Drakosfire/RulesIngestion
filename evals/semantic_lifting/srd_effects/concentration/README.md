# H4 · concentration after damage

[Plan](plan.json) · [Revision 8](https://github.com/Drakosfire/DungeonOverMind/pull/240)

The compiler connects the holder’s maintenance source to the page 179
check and the pinned allocation policy. Recipient subscriptions follow
the stop and repeat rules already compiled for the maintained effect.
No new timer or roll generator. No model calls or live admission.

Use DungeonOverMind 23258c7c as OM, RulesEngine as RE, the private
revision 5 native.zip as ARCHIVE and the reviewed de2ab44 SRD archive
as FIXTURES. Export OM and RE. From the locked RulesIngestion environment
run these commands with a fresh private output directory.

```sh
python -m scripts.concentration_build "$ARCHIVE" "$FIXTURES"
python -m scripts.concentration_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/subscriptions"
```

## Results and design decisions

**Seven vectors passed across four reviewed scenarios.** The original
SRD candidate contains rules_graph/srd-damage-concentration-outcomes.json
and damage-concentration-replay.py. Preserve those as the reference.
The [scorer](../../../../scripts/concentration_replay.py) reads all seven
vectors from the frozen archive and compares the complete in-scope projection.

| Incoming and adjustment | Taken | HP result | Maintenance |
|---|---:|---|---|
| 55 resisted | 27 | 30 temporary becomes 3, actual stays 20 | Total 13 meets DC 13 |
| 55 resisted | 27 | 20 temporary becomes 0, actual falls to 13 | Total 12 fails DC 13 and releases both recipients |
| 55 resisted then doubled | 54 | 60 temporary becomes 6, actual stays 20 | Await DC 27 |
| 55 against immunity | 0 | Both pools unchanged | No check |
| 1 resisted | 0 | Both pools unchanged | Trigger needs a ruling |
| 16 doubled, 25 temporary | 32 | 7 actual falls to zero | Supplied Unconscious implies Incapacitated and ends maintenance |
| 16 doubled, 5 temporary | 32 | 7 actual falls to zero | Supplied death ends maintenance |

The last two vectors are conditional. The adapter supplies the independently
specified terminal states, which also appear in the reference outputs.
It does not prove how those states arise. Both retain DC 16 as the
hypothetical check and leave timing unspecified. A separate zero crossing
without terminal facts holds. No death inference, concentration exemptions,
active feature lookup, cross-tick scheduling or writes. In particular,
ranger_relentless_hunter is a known exception outside the qualified controls.

### Preserve these distinctions

1. The graph already specifies the divisor, floor, cap and damage basis.
   Connect the page 179 rule to the common amount after mitigation and
   before HP allocation. The joined page 187 rounding rule avoids weakening
   evidence requirements on the mixed PDF and joined fraction reference.
   The compiler checks ownership, the general comparison and interruption
   semantics. The original spell and effect artifacts remain pinned.
2. One simultaneous hit can concern a holder, a recipient, or both across
   several independent casts. Scope decisions by occurrence, maintained
   cast and actor. A shared Circle of Death roll of 35 prompted DC 17 on
   a fully buffered holder, woke only the damaged Sleep recipient and
   requested a Wisdom repeat with Advantage for another caster’s Hideous
   Laughter. Failing the holder’s save canceled the remaining Sleep grant
   and repeat, leaving the unrelated prompt intact. Opposite answers
   preserved Sleep on the other target and ended Laughter. A second
   control woke two recipients at the same fictional tick.
3. When both a holder and a recipient need a roll under the same cast,
   asking for both at once risks a stale answer after parent cancellation.
   Queue the holder first, then one dependent decision at a time. This
   is a scheduling choice within the adapter. It is not a timing claim
   about the SRD. Keep independent casts available together.
4. A successful Acid Splash save produces no hit. A nonimmune adjusted
   zero remains a ruling. Inflict Wounds controls exercise minimum DC 10
   and the page 179 maximum DC 30 with 63 damage.
5. Resume with the same original inputs and accumulated replies. Partial
   frames can explain a decision but cannot commit HP or the ledger.
   The host must preserve an authoritative ledger and apply the settled
   proposal atomically. See the [Rust contract](https://github.com/Drakosfire/RulesEngine/blob/dc1785a/contracts/concentration.md).

## Reproduction and limits

Use RulesEngine dc1785a. Export CARGO_TARGET_DIR as well as OM and RE.
Use a fresh private output path per invocation.

```sh
(cd "$RE" && cargo test --locked --all-features && cargo build --locked --release --features controls)
python -m scripts.concentration_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/scored" --score
```

* Revision 8 archive 0c87d140491e8d0bd960a938a44379ebac1d8a7d85d131005ab0c862ed92d0ea.
  Subscription 1aef593a0d03085dac2750ff7ae9dd92ec4f3bb7073938dc8eb1558102a77df5
  has 17 joined units. The builder also reconstructs and verifies the
  revision 5 lifecycle and revision 7 allocation controls. Removing any
  of six required role bindings blocked construction.
* Final receipts 95e7dedf748ed3a2e27c1935 and 7eb84185e9a0e03c492b493f
  reproduced identical files. Reviewed result digest
  228e06b4813133d1065b8440b816e6a75da02a95b922e730f974a6a8a46cecd8.
  Eight negative cases rejected duplicate or mistyped replies, stale
  ticks, changed or duplicate histories, replay and altered admission.
  One local rebuild and replay took 1.424 seconds excluding compilation.
  This is an offline harness measurement, not interactive latency.
* 147 semantic lifting tests, 11 Rust controls tests, three default
  Rust tests, formatting and Clippy passed. The default build still
  warns about unused serde with controls disabled. The prior [allocation
  replay](../mitigation/README.md) retained 14 fixture projections,
  three integrated casts, 11 rejections and all 15 original save examples
  with 52 rejections. [Lifecycle replay](../README.md#replay-the-merged-result)
  passed all 14 Sleep histories under both identities and seven Laughter
  histories. No automatic ingestion or production change.
