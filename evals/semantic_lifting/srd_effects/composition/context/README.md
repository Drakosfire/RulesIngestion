# H4 · Contextual grants, dependent entities and compound wards

[Single catalog](../../catalog.csv) · [Prior evidence](../agency/README.md#final-convergence) · [Registration](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-context-predicates.md)

**[Final convergence](#final-convergence)** · 147 → 165 complete. Six controls
and twelve additional spells under frozen consumers. Two partial
and 172 held across 339. Offline only.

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
  fixtures. The final comparison below resolved both.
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

## Dependent entities

155 → 160 complete, two partial and 177 held. Both controls and
three of 180 additional holds qualified. Ten of fifteen named cases
remain held. The comparison preserved all 156 earlier records and
checked 1,238 ordinary requests, 61 inherited combinations and
1,176 graph mutations. Check renewal separately (44028e61).

* The native creature edges already connected Summon Dragon to one
  profile, and Animate Dead to two forms. The reference and its
  definition are different owners. Reuse their statistics and attacks.
  The older Buddy companion export is a pinned card, not a general
  producer of executable creatures. No live provider changed.
* Some stored evidence IDs are only page anchors. Verify the physical
  edition, image, contiguous units, fingerprints and hashes. The OCR
  tables lost cells and even read a 13 as I3. The reviewed numbers are
  from the original PDF tables checked against the Gold claims. Retain
  the locators and the original text. See [span manifest](pages.json).
* Use a single private actor frame. A spirit scales with slot, shares
  its caster's initiative, and has a separate turn. Its shared
  resistance and breath type are separate choices. Verify critical
  damage, an independent miss, a shared cone and different saves.
  The manifestation ends at zero. The caster's shared resistance
  follows the source lifetime.
* Mental group direction spends one Bonus Action. An expired order
  cannot delete a body. Renewal takes the actual damaged, ordered
  actor from an earlier cast and preserves both HP and intent.
  Reject expired authority, the wrong creator or a different profile.
  Check vulnerability, survival and the Radiant exception. Later
  observations are supplied by the host. The output is provisional.
* The transferable manifestations have different constraints. A disk
  follows across low obstacles but drops an overload. A hand gets an
  initial interaction and later Magic actions. A servant can sustain
  a simple task and can be destroyed. These do not establish the
  separate creature actions required for other summons.

### Failed arms

The first attempt 1ed8ebc4c07784657cc826ba (10.07 s) checked a new
turn owner against the roster before casting. Use the updated roster.
The next two refusals were fixture defects. e5dd72015af9869e0c6b4d04
(10.41 s) targeted a different ID from the created Zombie. In
8c60abd43787d376554d8384 (11.23 s) a dismissal lacked an identity.
Keep the missing recipient refusal alongside the corrected positive.
No blocked run earned promotion.

### Reproduction

Use entities and entities-transfer with RulesIngestion 6e804c5b,
RulesEngine ec9556ca and DungeonOverMind 5d1c2ee9. Set SRD to the
original PDF and PAGES to the directory containing the Stage B page
folders. Keep the paired parent. Run the [same loop](#reproduction).

| Arm | Receipts | Time | Peak KiB | Digest |
|---|---|---|---:|---|
| Controls | f906a3a2bae942962dc660d6 / fcad39c73d8aa753e422a3bc | 12.71 / 12.98 | 600900 | 18f28226 |
| Transfer | 73b62c38d5e37d036f278c24 / 6caab8d8203e2dd002374e25 | 12.73 / 12.96 | 597736 | f61dba25 |

## Compound wards

160 → 163 complete. Both controls passed. Forcecage transferred
among 175 other holds. Nine of twelve wards still require work.
See the [decision](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-context-enclosures.md)
and the remaining obligations in the [single catalog](../../catalog.csv).

* Magic Circle joins geometry, protected side, selected types,
  voluntary crossing, the entry save and incoming attack context.
  Reversal changes both the prohibited direction and protected side.
  A forced crossing is possible. A qualifying teleport uses the
  actual Charisma roll and the DC of each source. Different origins
  can disagree about the same face. Never return at the first success.
* Private Sanctum contributes independent channel filters. A barrier
  can stop sound while permitting sight. A sensor can start inside.
  Targeting a creature and crossing the perimeter are separate tests.
  Require the host to attest the same site on consecutive days.
  Day 364 expires normally. Day 365 persists until dispelled.
* Forcecage reuses placement, payment and saved passage. Its
  full and partial placement, cage and box, Ethereal exclusion,
  failed escape cost and dispel exception were anticipated in the
  compiler before freeze. This is a measured transfer under that
  contract. It gives no evidence of discovering unknown semantics.
  An outward push is a direction for the host to place the subject.
  A wasted escape is reported to the caller. H4 has no live ledger.
* Whole-source suspension preserves expiry. Antimagic Field needs
  finer scope for areas, portals and items. Its two different owners
  also collide on the same field name. A targeted dispel observation
  can remove a source here. It does not qualify Dispel Magic. Stored
  releases, mobile damage isolation, structural sections and selective
  component dispels remain separate obligations.

## Final convergence

163 → **165 complete, two partial and 172 held**. Reconciled every
remaining 174 against the same frozen consumers. Normalize a willing
target on the single recipient owner and move a duplicate base slot
to a verified assertion only when equal to the header. Mage Armor and
Calm Emotions then passed the original oracles. No new execution
operation was needed. Inspect field ownership before proposing one.

* Of the initial 40, 8 of 13 conditional, 5 of 15 entity and 3 of
  12 ward candidates passed. Haste and Mage Armor both came from AC
  formula. They bring the total to 18 across the original 190.
  All further holds were submitted through the same reader with the
  available Gold facts. A failed compilation is evidence of a stop
  on this graph, not proof that no other faithful encoding exists.
* 313 inherited requests and 994 linked requests (331 settled, 663
  refused), 1,265 mutation checks, 61 earlier combinations and 41
  new ones (15 settled, 26 refused). Replaying renamed identities
  and the second seed does not multiply the counts. Compare ordinary
  traces, renamed traces, earlier immutable rows and the renewal
  digest. All 1,411 nonspell records are unchanged.
* A protected attack can cancel an opposing advantage. Restricted
  actions and extra opportunities share a turn ledger. A controller
  can still own a body while unable to spend another action. An order
  does not override a crossing denial. Expiring authority releases the
  body. Suppressing a summoned source withdraws its shared resistance.
  Ending one blocker leaves other blockers intact. A suppressed ward
  still expires on its original schedule.
* First integration be4d4fbf975c2e13d38be248 stopped after 12.49 s.
  The oracle expected a Frightened entry on an immune dragon. Keep
  the immunity and separately assert Prone is admitted. Only the
  comparison identifier and oracle changed. Repeated controls and
  transfer reports matched the first two reports byte for byte.
  Keep the original registrations for the failed comparison.

### Reproduce the final freeze

Use RulesIngestion f22d7bb2, RulesEngine 637a2e5e and DungeonOverMind
8f26fc5b with the paired parent, original PDF and page directory.
Use the [same loop](#reproduction) for enclosures, enclosures-transfer
and integration in that order. Run before promoting the catalog.
Keep the previous catalog for the parent baseline. The 166 records
include restricted Sunburst. Partial programs remain excluded.

| Arm | Receipts | Time (s) | Peak KiB | Digest |
|---|---|---|---:|---|
| Controls | eeb388af0ee11a29c6eca363 / 573448ef6ebb4f7729261632 | 12.73 / 12.76 | 598832 | 4c4404eb |
| Transfer | 82f6996e5e5f8d3898f347bd / 47dca00c6fc8b790910c0078 | 12.24 / 12.43 | 598188 | 2ba84978 |
| Integration | ce88f7dbc8552b55ab1b40b8 / fc92ed686422bf29d9896fca | 12.74 / 12.39 | 597620 | 478ba7d8 |
