# H4 · Contextual grants, dependent entities and compound wards

[Single catalog](../../catalog.csv) · [Prior evidence](../agency/README.md#final-convergence) · [Registration](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-context-predicates.md)

## Conditional grants and roll context

147 → 155 complete, two partial, 182 held. Slow and Foresight
qualified. Six of 188 further holds transferred. Five were among
the other eleven named candidates. Haste came from AC formula.
The 156 records include restricted Sunburst. Never count it as complete.

* Selection and roll direction are independent. Foresight benefits
  the holder and penalizes an incoming attacker. Two holders can
  cancel both modes on the same attack. Reuse the contest resolver.
* The target owner of Slow needed a missing save, cube, capacity
  and retry. A spent Action denies a Bonus Action and vice versa.
  A missed end save cannot be skipped on leaving an observed turn.
  A successful save releases just its recipient. The 25th percentile
  fails a somatic cast and the 26th succeeds.
* Enthrall distinguishes fighting from eligible listeners. Glibness
  offers a replacement face even when it would lower a roll. Pass
  without Trace uses observed membership. Mind Blank returns typed
  protection decisions. Freedom of Movement shares the travel ledger.
  Haste grants a separate restricted opportunity and imposes lethargy
  on release. Turn boundaries, magical classification and the D20 facts
  still come from the host. These are offline proposals.
* Calm Emotions repeats the header slot on its rule. Mage Armor uses
  a different willingness field. Preserve both stops and the unscored
  fixtures. Test faithful normalization in the final comparison.
  The other holds still need multi-branch saves, consumed components,
  curse tiers, retaliation or indefinite stasis.
* Preflight setup initially pointed to a local copy of the graph
  editor. Corrected the pin to the existing agency editor before
  either run. No new editor or binary per spell.

### Reproduction

Follow the [previous replay](../agency/README.md#reproduction) through
synthesis. Keep ACT and all earlier artifacts in their original places.
Use a fresh OUT directory named context beside agency. Retain the same
toolchain and paths. Use the actual paired executable, or register a
fresh comparison if the binary changes. The public reports contain
digests, decisions and counts. The paired Gold and compiled artifacts
remain private. From RulesEngine build the probe, then from RulesIngestion
run the phase loop with the stated revisions.

    CARGO_TARGET_DIR="$OUT/target" cargo build --offline --locked --features controls --bin composition-probe

    FXM=evals.semantic_lifting.srd_effects.composition.context
    for stage in predicates predicates-transfer
    do
        python -m "$FXM.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$FXM.study" "$stage" "$OUT/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$OUT/${stage}17$ext" "$OUT/${stage}71$ext"
        done
        cmp "$OUT/${stage}17" "evals/semantic_lifting/srd_effects/composition/context/$stage-receipt.json"
    done

Use the [catalog refresh](../linked/README.md#refresh-the-shared-catalog).
The graph facts use the native rule owners. Inputs are anticipated.
No inference or live changes. Times are seconds for seeds 17 and 71.
Peak memory is the larger KiB figure. Timings include the inherited
proofs and all 61 earlier combination cases.

RulesIngestion 9796150b, RulesEngine 7a4200a6, DungeonOverMind 53c858a1.

| Arm | Receipts | Time | Peak KiB | Digest |
|---|---|---|---:|---|
| Controls | 4ce550dc88ee64250bd4ee1b / 290d7f8cb5153957745aa51d | 11.39 / 11.56 | 597756 | 8d2443f5 |
| Transfer | 9374944cb93a9688f0d1da05 / a042790c0407116594f7ed5a | 11.61 / 11.47 | 597696 | 97642b1b |

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
