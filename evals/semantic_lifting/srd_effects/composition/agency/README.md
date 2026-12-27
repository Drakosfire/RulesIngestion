# H4 · Communication, movement and constraints on choice

[One catalog](../../catalog.csv) · [Earlier proof](../interaction/README.md#final-convergence) · [Registered question](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-agency-communication.md)

**147 complete, 2 partial, 190 held.** Of 31 additions, 25 transferred
through Gold alone after each freeze. Six were development controls.
[Final convergence](#final-convergence) reproduced zero further gains.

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

## Behavioral control

138 → 147 complete. Two partial. 190 held. Command and Suggestion
qualified. Seven other spells transferred out of 197 holds. Nine of
the twelve original candidates qualified. All preceding ordinary and
opaque behavior was preserved. Reproduce using control and
control-transfer, keeping both earlier pairs.

* A one-word direction has no spell duration but has a pending
  next-turn obligation. Use the observed target turn, close that
  obligation on departure and reject a missing due turn. Keep
  reactions available under a prohibition limited to movement,
  actions and Bonus Actions. A recorded displacement costs no movement.
* Suggestion and Mass Suggestion share recipient eligibility, a
  host-adjudicated activity and an independent exit on completion
  or qualifying harm. The comprehension check belongs at delivery.
  Losing translation later cannot revoke a previously understood task.
* The three Dominate roots already link to **one command owner and one
  reaction owner**. Resolving by owner ID or reading only direct
  has_rule edges would miss them. Follow the relationship from the
  save, bind the Charmed definition once and apply its social and
  targeting restrictions. Test both reaction budgets. A later order
  requires a functioning link. A successful retry releases that target.
  Keep incompatible instructions pending a reasoned host choice.
* Compulsion spends a Bonus Action and retries after the observed
  movement. Confusion chooses from the existing closed roll intervals
  and retries at turn end. Geas checks understanding, the daily
  counter, violation damage, slot lifetime and the three named ending
  relationships. The host attests a completed removal occurrence.
  This grants no execution credit to the remedies themselves.

Irresistible Dance has competing movement owners on success and failure.
Qualify the two branches separately before binding an action retry.
Modify Memory lacks complete limits and completion semantics. Planar
Binding has unsupported target evidence and a service duration that
interacts with its original summon. All three stay held.

### Why we repeated the comparison

Review found that a separate proposed step could bypass a restriction
already returned to the host. Apply the restriction before spending
the movement or action. Keep an observed displacement distinct.
An initial Rust test build also needed the new link state in its
appearance fixture. The first enforcement attempt c253a55e1e626b1a2e050e8e
refused promotion after 9.74 seconds because it accepted a skipped turn.
The corrected guard 6b5611ddb7d7d5e9a7782d87 took 11.05 seconds.
Only the mixed-save Command trace changed. It formerly left the failed
recipient active after the next recipient began its turn.

See the [registered correction](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-agency-turn.md).
Reverse just those stale pending fields in a copy and require the
original whole-suite digest. Require exact Gold, compiled artifact
and every unrelated proof across both pairs. The unpromoted reports
remain in initial. The accepted pair includes this check. Across the
ordinary suites there are 1,079 requests and 1,006 mutation refusals.

| Arm | Receipt pair | Times | Peak KiB | Report |
|---|---|---|---:|---|
| First controls | 96c5d4e3f780aefdeec3769f / 882daf02ae7d99f59e994da5 | 10.96 / 10.96 | 597192 | 9ab7f417 |
| First transfer | 209b326def5b85261f4177f8 / a8ca619b6187d83ac12d9b4c | 11.02 / 11.38 | 596784 | 1f07d9ce |
| Revised controls | 850f915de32a782153de0bb1 / b8f5deb1ef9354168e3eed4d | 11.21 / 10.89 | 596540 | 2eedc0d8 |
| Revised transfer | 573f5c70d09244ac8a70df41 / 77ad12ff1b5f086edf1b9f3b | 11.41 / 11.51 | 597756 | 8f6908b3 |

Use RulesIngestion f08c6ee2, RulesEngine 8ddfe55 and DungeonOverMind c5c4376e.

## Final convergence

| Phase | Controls | Gold-only gains / holds attempted | Named complete / tested |
|---|---:|---:|---:|
| Communication | 2 | 7 / 219 | 9 / 18 |
| Movement | 2 | 11 / 210 | 12 / 23 |
| Control | 2 | 7 / 197 | 9 / 12 |
| Combined | 0 | 0 / 190 | 30 / 53 cumulative |

The same compiler and engine evaluated the remaining 190 roots with
all three families and earlier appearance and disclosure roles enabled.
109 first diagnostics changed. No additional program qualified.
Inspect the latest stop in **basis**, the reviewed obligations in
**remaining**, and the [full diagnostics](synthesis-receipt.json).
The 23 named holds are the remaining communication, movement,
relocation and control groups. Maze was the one gain beyond them.
All 116 starting programs and their trace hashes, both partial statuses
and 1,411 other catalog entries were preserved. The 148 records include
one limited program. Count only 147 complete spells.

The [combined cases](control.py) ran 24 positive examples and 37
expected refusals, each again with opaque graph identities. These
are separate from 1,079 ordinary requests and 1,006 mutation checks.

* An applicable Tiny Hut prevented a Message and movement through
  its boundary. Suppression allowed passage. Restoration blocked
  it again. Misty Step checked destination visibility separately
  from a ward's crossing and slot threshold.
* A required approach cannot supply its own Fly Speed. Independent
  flight can make the route possible. Suppressing flight or blocking
  the route removes that option. A specific next-turn obligation
  cannot restrict a later turn.
* Literal comprehension permits understanding a Suggestion but
  cannot deliver a Message. Suppression prevents fresh translation.
  An understood task persists. A muted control link prevents new
  orders but does not erase the last one.
* Conflicting independent obligations require an explicit host
  decision. Damage followed by a successful save restored choice.
  Reject rulings that name no applicable source.

A shared channel does not supply a summoned actor or schedule its
turn. Travel eligibility does not implement a compound ward. A form
must restore equipment, defenses and permissions together. Moving
sources still need observed crossings and their own consequences.
Projection of a voice does not grant a remote sense or resolve
discovery. These remain held even when one constituent works.

### Reproducing the negative result

The original positive-gain gate **blocked** 6acc2c1531fe536a3efd3769
after 11.51 seconds. The separate [verification contract](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-agency-verification.md)
requires zero gains, the exact blocked report digest and the complete
prior behavior. It cannot promote a spell. Use the control revisions
above with the final verification files and DungeonOverMind 83622ea9.
Keep the parent pairs. The original synthesis check validates pins.
Running its positive-gain comparison is expected to fail.

    python -m "$LABM.study" synthesis
    python -m "$LABM.verify"
    for seed in 17 71
    do
        PYTHONHASHSEED=$seed python -m "$LABM.verify" "$ACT/synthesis$seed"
    done
    for ext in '' .gold .compiled
    do
        cmp "$ACT/synthesis17$ext" "$ACT/synthesis71$ext"
    done
    cmp "$ACT/synthesis17" evals/semantic_lifting/srd_effects/composition/agency/synthesis-receipt.json

| Arm | Receipt pair | Times | Peak KiB | Report |
|---|---|---|---:|---|
| Verification | 21f6d2f68cb822430800caed / ba8430015a987dc0d56c0e30 | 11.85 / 11.72 | 596564 | e7951e16 |

Compare the compiled rows as well as diagnostics. A changed first
refusal shows that a different reader reached the evidence. Only
new complete behavior can increase coverage.
