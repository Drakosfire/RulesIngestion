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

## Movement and relocation

125 → 138 complete. Two partial. 199 held. Fly and Misty Step qualified.
Eleven of 210 other holds transferred under unchanged consumers. Twelve
of the 23 primary movement or relocation candidates now qualify. Maze
came from the dependent effect group. A review label would have missed it.

* Jump and Spider Climb share willing touch and higher-slot capacity
  with flight. Water Breathing adds a capability without replacing the
  original. Water Walk separates voluntary transit from a fall and
  preserves heat. Expeditious Retreat adds turn-scoped movement.
* Track feet spent by turn and actor across grants. Do not sum two
  Fly Speeds. Test falling only when the last source is lost. The
  host supplies aloft, available support and valid path observations.
  Displacement observed after the fact spends no voluntary movement.
  Dissonant Whispers uses the existing save and damage allocation, then
  requires a safe route and an available reaction after damage.
* The teleport glossary excludes a physical sweep. A casting boundary
  can still deny a transition. Dimension Door assesses the whole party
  before proposing arrival. Collision invokes allocation independently
  for each traveler. Word of Recall separates site designation from
  transport. Plane Shift checks attunement and distinguishes a host
  destination from a known circle. Transport via Plants charges for
  the linked passage. Maze returns to the observed original space or
  nearest available space after Study, release or expiry.

### Remaining holds

Blink lacks verified disappearance and perception owners. Teleport
and Teleportation Circle retain incomplete table or sigil owners.
Astral Projection needs two bodies, linked life and per-person pricing.
Etherealness needs plane exceptions, a non-concentration maximum
duration and shunting. Tree Stride requires a same-turn tree search,
choice and forced exit. Feather Fall requires a pending fall interrupt.
Gust of Wind couples push to environmental changes. Levitate needs
altitude control and a gentle landing. Telekinesis switches among
distinct grips with suspension and object handling. Time Stop inserts
turns and interrupts them on a newly affected subject. Keep each held.

Repeat the paired loop with movement and movement-transfer using
RulesIngestion 8b6084f3, RulesEngine 5d749ea and DungeonOverMind cff85e4f.
The first Rust build failed on a redundant error propagation operator.
It was corrected before the measured runs. Both seeds matched on all
139 records, 959 requests and 891 graph mutation checks.

| Arm | Receipt pair | Times | Peak KiB | Report |
|---|---|---|---:|---|
| Movement | a444247986a5d57bc1b98560 / 7d0b560456582ead531d71a5 | 11.76 / 11.35 | 595876 | 1c2ad598 |
| Transfer | 81b51175623bb920ed708d0e / fc63ce43f6f2e68cf3abee62 | 11.64 / 11.63 | 595892 | c711d89d |
