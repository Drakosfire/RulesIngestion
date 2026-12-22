# H4 · damage after a legal cast

[Graph revision 6](https://github.com/Drakosfire/DungeonOverMind/pull/232) extends the frozen revision 5 archive. Set OM to that DungeonOverMind checkout and ARCHIVE to the original revision 5 native.zip. In the locked RulesIngestion environment run the commands below with a fresh private output directory.

```sh
python -m scripts.damage_build "$ARCHIVE"
python -m scripts.damage_build "$ARCHIVE" --out "$SCRATCH/damage"
```

The [gate](plan.json) pins the parent and reader. The builder additionally requires the exact successor hash. The compiler follows direct effect and scaling ownership, reads typed mechanical fields and rejects uncovered children. It derives one post-save route with joined proof units. Legal cast, eligible recipients, saves, level and rolled faces are external facts. This path does not expand the preparation profile or bypass its checks for an actual cast. Generated artifacts remain private.

## What transferred

The audit identified **111 damage spells**. This proof qualifies one operation on three reviewed examples. A single compiler and a single Rust binary resolved all three, with no spell-name dispatch. We authored the relationships and the test expectations. We did not test blind discovery, arbitrary spells or full casting.

| Control | Source representation | Observed result |
|---|---|---|
| Inflict Wounds | Count plus sides and slot increment on the effect | 2d10 totaling 13 gave 13 or 6. At slot 2 a total of 27 gave 13 on success. Slot 9 used ten dice. |
| Circle of Death | Die encoded in base_d8 with a separate higher-slot clause | One total of 35 gave 35, 17 and 35 despite reversed save order. Slot 7 added two dice and gave 39 and 79. Slot 9 used fourteen dice. |
| Acid Splash | Base die and table keyed by minimum character level | Levels 1, 4, 5, 10, 11, 16, 17 and 20 selected one through four dice. All eight successful saves gave zero. |

1. The parent already contains the shared roll and conditional half rules. The missing relationships were ownership of the amount and scaling clause, save roles, distribution and explicit success semantics. Do not infer half from the existence of a save. The common half rule has joined evidence for rounding down, even though the general fraction node also carries PDF-only references.
2. Structural aliases matter. Decode the die once, check any increment against its sides, order tier keys numerically and require the correct level source. Do not invent a slot for a cantrip. Keep slot bounds and character bounds within this reviewed SRD profile.
3. A roll belongs to the event. Save results belong to identified recipients. Sum once, reduce independently, then propose the complete result. Keep zero separate from a positive damage occurrence. An empty or incomplete outcome set cannot advance the ledger.
4. Keep post-save qualification separate from initial grant resolution. The level-one profile cannot authorize arbitrary higher-level casts. The caller still certifies the cast, timing and complete target set and supplies final save outcomes and dice. The result precedes mitigation, temporary HP, HP, damage-triggered checks and all live writes. Retry protection depends on stable cast IDs and an authoritative ledger persisted atomically with effects. A fresh ledger cannot detect an earlier execution.
5. The seven save, damage and scaling candidates in the [audit](../spell_coverage/FINDINGS.md) still vary. Split damage types, cover, reaction timing and secondary targeting require additional review. Do not extend the proof to all seven. Keep the prior frozen audit intact.

## Reproduce the transfer

Use DungeonOverMind 3ff09c00, [RulesEngine 4db0569](https://github.com/Drakosfire/RulesEngine/blob/4db0569/contracts/save-damage.md) and this checkout. Export OM and CARGO_TARGET_DIR. Use a new output directory each time.

```sh
(cd "$RE" && cargo test --locked --all-features && cargo build --locked --release --features controls)
python -m scripts.damage_build "$ARCHIVE" --out "$SCRATCH/scored" --score
```

The [black-box controls](../../../../scripts/damage_replay.py) run after all artifacts have been constructed. They compare 15 casts against explicit expected amounts, repeat each batch, and check 52 rejections including malformed outcomes, illegal levels and faces, duplicate IDs, persisted retry, foreign ruleset, extra recipients and rehashed artifact changes. The compiler separately renames each root and its owned rules and rejects missing physical support, missing success semantics and contradictory abilities on all three. These are local controls with a known cohort.

* Parent 880065c8d0c3291e37455bf5d2e52fb7c334bc4b630e6346c3003dd03bb3f5ae. Successor 9ea10f300f14a35540c9385639c368f0d67d731c0211aa4991b1b504bb7b4583. The gate freezes the parent. The builder verifies the successor. The [pins](https://github.com/Drakosfire/RulesEngine/blob/4db0569/src/damage.in) bind the compiler and proof bytes.
* Scored receipts 5e1a6a97d8365353189b54e0 and 28f5dcee4bd14539809d2ff7 reproduced the same private files and outcome digests. Local release binary 19bcc1ac8a1f140db67baa6f29fc0810e07b1578173d6735a24a0fae1f4e2e19. Rebuilding on another toolchain may change that digest.
* [Prior replay instructions](../README.md#replay-the-merged-result) passed unchanged against the new binary set. Sleep 14 original and 14 renamed plus the interruption chain and six invalid histories, receipt 90d85259bac0cf9b67175ae1. Hideous Laughter seven histories and foreign boundary rejection, receipt 4e47560839166b8f08f378ab. Both rebuilt the exact parent. Earlier historical registrations still require their pinned source revisions.
