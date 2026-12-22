# H4 · mitigation and HP allocation

[Plan](plan.json) · [Revision 7](https://github.com/Drakosfire/DungeonOverMind/pull/236)

Set OM to DungeonOverMind at 716cb133 and RE to RulesEngine with the
original damage pins. ARCHIVE is the private revision 5 native.zip and
FIXTURES the reviewed de2ab44 SRD candidate archive. Run from RulesIngestion
with its locked environment and a fresh private output directory.

```sh
python -m scripts.mitigation_build "$ARCHIVE" "$FIXTURES"
python -m scripts.mitigation_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/allocation"
```

The gate verifies the inputs. Revision 6 must reproduce the original
three pinned programs. Revision 7 follows their common roll to one
allocation policy with 24 source units. Evidence and stage controls
must pass before output. No fixture enters the compiler.

## What we learned · December 22, 2026

**One policy, three spell programs.** The [compiler](../../../../semantic_lifting/mitigation.py)
follows effect ownership and the amount role to the common damage roll.
Revision 7 adds eight relationships and two sets of HP facts. The factors,
category cap, application order and zero-HP alternatives already existed.
All original spell digests survived. In a separate synthetic check,
changing the divisor to three and multiplier to four changed the compiled
fields. Rust tests also exercise those factors and conservation across
100 amounts. No action names enter the allocation arithmetic.

| Circle of Death, shared total 35 | After save | Taken | Temporary HP lost | HP lost | HP left | Excess |
|---|---:|---:|---:|---:|---:|---:|
| Success, two sources of resistance | 17 | 8 | 5 | 3 | 41 | 0 |
| Failure, two sources of vulnerability | 35 | 70 | 0 | 45 | 0 | 25 |
| Failure, both defenses and immunity | 35 | 0 | 0 | 0 | 154 | 0 |

* Apply save rounding and resistance rounding separately. The printed
  example gives 28 minus 5, halved down to 11, then doubled to 22.
  Opposite defenses do not cancel on odd amounts. Duplicate active sources
  remain visible. Inflict Wounds checked an ordered post-save penalty and
  multiplier before both defenses. Acid Splash ignored unrelated Necrotic
  resistance and kept a successful save at zero despite a positive adjustment.
* Preserve the reason for zero. Immunity prevents damage. A successful
  save for none prevents it separately. A numeric zero after rounding
  leaves downstream trigger interpretation open. Never infer an event
  from a change in HP alone.
* Damage taken equals temporary HP absorbed plus actual HP lost plus
  excess. A resisted 55 deals 27 whether the recipient has 30 or 20
  temporary HP. Actual HP loss is 0 or 7 respectively. Later concentration
  work needs 27 in both cases. This proof does not roll a check.
* Dropping to zero differs from starting there. Keep excess for later
  adjudication. At zero, flag full absorption if a trigger depends on it
  and flag the lethal comparison if using pre-buffer versus post-buffer
  amounts would change it. When both matter, settle the trigger first.
  No death, stability or unconsciousness decision is made.
* The [Rust contract](https://github.com/Drakosfire/RulesEngine/blob/8aff9eb/contracts/allocation.md)
  consumes an explicit current snapshot per recipient and one damage type.
  The host must supply active source IDs, exact type keys, qualified adjustments,
  saves and faces. It must persist proposals and the ledger atomically.
  Failed batches emit nothing. Stable retries require the same ledger.
  No automatic defense discovery, mixed-type ordering or gameplay changes.

## Replay and verification

Use the original input paths above and RulesEngine 8aff9eb. Export
CARGO_TARGET_DIR, OM and RE. Run with a fresh directory each time.

```sh
(cd "$RE" && cargo test --locked --all-features && cargo build --locked --release --features controls)
python -m scripts.mitigation_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/scored" --score
```

The [adapter](../../../../scripts/mitigation_replay.py) checks 14 allocation
examples from 12 reviewed cases. Page 17 supplies three mitigation and
two drop examples. Page 18 supplies the buffer example. Three damage
and concentration cases supply five checks and three zero-HP buffer
cases supply three checks. The archived numeric fixtures are read directly.
Narrative cases are manually transcribed and keyed to frozen originals.
Only in-scope outcomes were checked. The terminal concentration case,
healing, death saves, optional knockout and stability are outside this claim.

The three integrated casts and 11 rejection checks cover recipient
completeness, duplicate defenses, wrong IDs, invalid HP, retry and a
rehashed policy. The [prior damage controls](../damage/README.md)
retained all 15 casts and 52 rejections. Both 14-case Sleep runs and
the seven-case Hideous Laughter replay also passed. 145 semantic lifting
tests and nine Rust controls tests passed. Default Rust tests passed with
the existing unused serde warning when controls are disabled.

* Successor 61f436cbedab4474264982fcbf8927e4415c690d6d6dccaaf4fa644f67a2bff4.
  Policy 741159dfd4298ac15a2e0e2c38fc9ff0074b678c464107b9ebc62c982b09fe3a.
* Scored receipts cc1cf85f4fb3d049d5facf8f and 88aa342376556eb17871071e
  reproduced identical files and outcome digests. Fixture result
  3d58cc52134dfc57718ece810385006db0faeaa817b733a8c962c83b55a6c956.
  One local full offline rebuild and replay took 0.674 seconds excluding
  Rust compilation. This does not measure Combat latency. No model calls.
