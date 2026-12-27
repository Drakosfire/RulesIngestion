# H4 · Communication, movement and constraints on choice

[One catalog](../../catalog.csv) · [Earlier proof](../interaction/README.md#final-convergence) · [Registered question](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-agency-communication.md)

## Communication and knowledge

116 → 125 complete. Two partial. 212 held. Message and Speak with
Animals qualified. Seven of 219 holds transferred through Gold alone.

* An exclusive listener can reply once. Thin lead, magical silence,
  material thickness and the independent level gate of a Tiny Hut
  can prevent delivery. Beast speech draws on the existing Influence
  relationship and preserves the scope of what a Beast might know.
* Comprehend Languages reads signed, heard or touched written meaning.
  It grants no channel. Telepathic Bond filters participants at binding
  and checks plane per delivery. Sending reports failure and can propose
  a future sender block. Alarm consumes an observed entry or touch,
  separate from an attempted crossing.
* Augury reads four existing linked table entries. Commune checks
  question count, unknown facts and short-answer permission. Divination
  uses the host-approved answer within a fixed horizon. Question risks
  come from casts since rest. Keep that count and any sender block in
  the host snapshot. Never infer a truthful sentence from a rule.
  Only the addressed result may reach the recipient. The trace and
  submitted evidence remain privileged.

### Remaining holds

Tongues and the range and exclusion for Commune with Nature still
lack verified support. Speak with Dead needs a death-time knowledge
boundary and a repeat lockout. Speak with Plants also changes terrain.
Animal Messenger needs timed travel and failed delivery. Dream binds
sleep, an alternative messenger and waking consequences. Contact Other
Plane needs a save with failure damage and recovery. Legend Lore needs
multipart pricing, subject significance and a failure sound. Magic Mouth
needs a persistent object, paid ritual, trigger and repeat policy.
These holds cannot be closed by a message channel alone.

### Reproduction

Start at the [paired convergence proof](../interaction/README.md#final-convergence)
with all earlier private variables and the saved WARD outputs, including
the original timing oracle. Keep the earlier binaries intact. Set ACT to
a fresh private directory named agency beside linked and interaction.
Use the named consumer revisions at each phase. Rebuild the probe into
ACT from RulesEngine. Use the exact artifact and hash-locked inputs or
register a new comparison. From RulesIngestion run the following loop,
preserving each phase's inputs for the next one.

    CARGO_TARGET_DIR="$ACT/target" cargo build --offline --locked --features controls --bin composition-probe

    LABM=evals.semantic_lifting.srd_effects.composition.agency
    for name in communication communication-transfer
    do
        python -m "$LABM.study" "$name"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$LABM.study" "$name" "$ACT/$name$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$ACT/${name}17$ext" "$ACT/${name}71$ext"
        done
    done

Use the [same catalog command](../linked/README.md#refresh-the-shared-catalog).
The renderer reads sibling directories. The latest stop appears in
basis, with longer field inventories retained in the receipt. Reviewed
remaining obligations carry the additional blockers. Timings below
are seconds for seeds 17 and 71. Peak memory is the larger KiB value.
No inference, cost or live writes. Cases are anticipated, never blind.
These counts measure reuse of a frozen implementation over authored Gold.

| Arm | Receipt pair | Times | Peak KiB | Report |
|---|---|---|---:|---|
| Communication | 90fcf1cc49d62d8aadb34552 / cd349abd2ac67d2daf9bbedf | 10.92 / 10.70 | 593656 | d6833ac9 |
| Transfer | ee4bed84e29fcb5032f2cdb1 / 06ecb7dbd83002baa6576f4d | 11.66 / 11.27 | 595932 | 10ba22fd |

Both seeds reproduced 126 records including restricted Sunburst,
814 requests and 783 graph mutations. The original 117 records
and their earlier proofs remain unchanged.

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Replay at RulesIngestion 849b1713, RulesEngine ad273d5 and DungeonOverMind 1f5b1b2f.
