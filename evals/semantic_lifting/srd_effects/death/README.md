# H4 · actor life after allocation

[Registered plan](plan.json) · [Graph delta](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/Plans/RulesGraph/srd-death.md)

Use the [concentration environment](../concentration/README.md) with the
revision 9 checkout of DungeonOverMind. Run the following in RulesIngestion.

```sh
python -m scripts.death_build "$ARCHIVE" "$FIXTURES"
python -m scripts.death_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/life"
```

The nested baseline reconstructs the unchanged allocation, spell and
subscription artifacts. A separate policy follows allocation and condition
roles. Every added edge must fail construction when removed. Neither
fixture answers nor character identities enter the compiler.

## Decision and evidence

**Passed offline.** [Revision 9](https://github.com/Drakosfire/DungeonOverMind/pull/244)
extends the existing reviewed graph. [RulesEngine 4fbbbf0](https://github.com/Drakosfire/RulesEngine/blob/4fbbbf0/contracts/life.md)
derives both previously supplied outcomes. No spell or actor identity
selects a death rule. This tests manually reviewed semantics on qualified
inputs. It establishes neither automatic discovery nor production readiness.

| Frozen control | Result |
| --- | --- |
| Seven damage and concentration vectors | 7/7 with no terminal labels, same outcomes as revision 8 |
| Page 17 | 9/9 in scope, six optional knockout and first aid rows deferred |
| Page 18 | 18/18 across saves, damage, stabilization, temporary HP and timed recovery |
| Three buffer scenarios | 12/12 including unresolved decisions and supplied readings |

The two holders each started at 7 of 20 HP and took 32 after mitigation.
25 temporary HP left exactly zero excess. Unconsciousness implied
Incapacitated and ended concentration. With 5 temporary HP the remaining
20 killed the holder. Neither left a pending concentration save. Preserve
the hypothetical DC and unspecified timing. A shared Circle of Death
also produced both outcomes in one cast. A separate loss of maximum HP
ended maintenance without a damage roll.

## What to preserve

1. Follow the existing HP remainder, Stable exception, GM exception and
   natural roll edges. Revision 9 supplies missing roles and condition
   semantics. The old Python death_save_resolution helper is an archived
   reference only. The compiler verifies fixed semantics and emits typed
   parameters for supported transitions. Rust owns the operators.
2. The drop uses excess after both pools. It does not cost a death save.
   A subsequent hit at zero breaks stability and counts failures. The
   page 18 reference counts the failure even on a lethal hit. Resolve
   full absorption before the lethal basis. A penetrating-only reading
   can make the second decision disappear. Preserve numeric-zero holds.
3. Zero HP, death and unconsciousness have different lifetimes. Record
   a source on the actor so releasing the maintained spell cannot remove
   it. Healing clears that source and counters. Prone and an independent
   grant survive. Drop held items once on entry. Project attack, save,
   awareness and movement consequences for the consumer.
4. Stable skips saves while still unconscious. Use the natural die for
   special results and the modified total otherwise. Replay strictly
   ordered supplied ticks. Cancel a pending request on stabilization,
   death or actual healing. Cancel a recovery interval when damage
   breaks stability. A stale reply cannot revive a character.
5. Keep the single occurrence with cast frames separate from later
   actor-only history. The host must supply an authoritative snapshot,
   eligible events, actual die results and GM choices, own the clock and
   ledger, reconcile sources and apply settled proposals atomically.
   No rest simulation beyond buffer expiry and supplied recovery hours,
   automatic feature lookup, knockout, revival, live writes or UI changes.

## Reproduce the score

Use DungeonOverMind 938344dc and RulesEngine 4fbbbf0. Export OM, RE and
CARGO_TARGET_DIR. Supply the private revision 5 native ZIP as ARCHIVE and
the original de2ab44 ZIP as FIXTURES. Use a fresh private output folder.

```sh
(cd "$RE" && cargo test --locked --all-features && cargo build --locked --release --features controls)
python -m scripts.death_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/scored" --score
```

* Release fa9db71575732900a05db1f1ea673e733e76eefa2b40b00d676aedd142d47756.
  Policy fc6134bb68518b64c4748c817650c0c0d8cdf6045deb33fc75037de8bf949678.
  One route, 28 joined units, 15 omitted-edge rejections.
* The initial score stopped at the inventory assertion. The archive
  contains 4 + 3 + 5 buffer vectors, not the anticipated 11. Correcting
  the count left all expectations unchanged. The initial construction
  metric counted 11 parameter groups. The final metric counts routes.
  The initial successful run had 73 records. Added maximum loss and
  joint adjudication coverage bring the final replay to 78 records.
* Receipts ba95b854a3e35ecc5f78667e and 7d11ed932797081abd06179a yielded
  identical policy bytes and record digest
  16e78741e478fe8f1cfd9ba8f4795cb23c73840846dc241570baf8937719b102.
  14 negative inputs rejected, including an altered and rehashed policy.
  Local rebuild and replay took 2.205 and 2.267 seconds excluding Rust
  compilation. No model calls or inference cost.
* 147 semantic lifting tests, 13 Rust controls tests, three default tests,
  formatting and Clippy passed. Prior concentration digest 228e06b4
  unchanged. Retained 15 spell damage examples, 14 allocation projections,
  three integrated casts, 14 Sleep histories under both identities and
  seven Hideous Laughter histories. These tests do not measure UI latency.
