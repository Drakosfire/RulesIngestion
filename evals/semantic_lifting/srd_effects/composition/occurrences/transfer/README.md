# H4 · Frozen transfer after the two walls

[Single catalog](../../../catalog.csv) · [Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-held260.md) · [Wall baseline](../README.md) · [Earlier reconciliation](../../reconcile/README.md)

[Current result and refresh](../../area_composition/transfer/README.md). This comparison describes the earlier state at 1154e21.

**No new complete spell in the tested graphs.** Keep 77 complete,
two partial and 260 held. No loss or promotion. Insect Plague shows why
adding more facts alone can stall even when the compiler reads the parts.

## Insect Plague, SRD 5.2.1

The original owners already link the sphere, Difficult Terrain, light
obscurement, damage, save and slot scaling. The source distinguishes
appearance, first entry and ending a turn inside. The same save is
limited to once per creature per turn across all three events. Splitting
them into separately charged subscriptions would overcharge.

1. **Original.** Delivery and audience roles reach the linked-action
   reader and stop at `ambiguous owner role`. Earlier area work stopped at
   `role`. We kept the existing owners and changed their area qualifications.
2. **Single exposure.** Joining the two dictionaries yields `extent`.
   The [geometry reader](../../../../../../semantic_lifting/areas.py)
   sees base_slot on damage and asks for radius growth. The radius is
   fixed. Retaining 5 under base_slot_level changed only the key and
   its inventory. The next stop was `obscurement`. This is a verified
   field collision. That reader also uses a fixed damage pool here.
3. **Subscriptions.** Normalize the schedule, growth and half-damage
   links on the damage owner. The [multi-step binder](../../../../../../semantic_lifting/exposures.py)
   requires a solid wall blocking sight. A sphere fails at `wall`.
   Substituting an opaque wall or dropping visibility would change play.
4. **Isolated reads of the same reopened graph.** The production of a
   20-foot sphere, one extra foot of movement per foot, and one Constitution
   save step all succeeded independently. The step carries 4d10 Piercing,
   one more d10 per slot above five, shared initial roll, half on success
   and the common three-event limit. The light obscurement read failed.
   These are compiler observations. No Insect Plague program reached Rust.

**Design consequence.** Keep growth local to the owner. Compose existing
shape, passive effects and subscriptions independently. Give visibility
a specific check scope. The Gold glossary describes disadvantage on
sight-based Wisdom (Perception). The current [area observer](https://github.com/Drakosfire/RulesEngine/blob/cad05b9/src/lifecycle/subscriptions/life/composition/area/observe.rs)
can make sight checks fail under heavy obscurement. It lacks this lighter
contribution. This is a code finding, distinct from a missing source fact
or a measured compiler stop. Verify an actual cast, shared save allowance,
unchanged radius, sight versus hearing and expiry before admission.

## Other selected treatments

All [six proposals](bindings.json) retain the native owners and earlier
obligations. New diagnostic roles can themselves cause an early refusal.
The bindings are a bounded probe, not a comprehensive transcription.
The end event named own_turn_ends_in_wall is the existing compiler token
for an occupant's end. Physical shape stays with the boundary.

| Spell | Observed decision with subscriptions | Additional reviewed obligations |
|---|---|---|
| Cloudkill | range, then wall with the identical 120-foot header alone | The duplicate root field hid a second gate. Moving fog crossing a stationary creature needs a source movement event and a shared save allowance. |
| Incendiary Cloud | wall | Retain chosen direction, wind dispersal, fixed dice and crossings. The area entering a space differs from an actor entering it. |
| Wall of Ice | unknown occurrence | Separate push, destructible sections, breach replacement and differently scaling pools. |
| Wind Wall | unknown occurrence | Preserve a continuous path, filtered passage and projectile exceptions. |
| Web | geometry | A cube has support and local burning clocks. Keep restraint, escape and checks distinct from ignition. |

## What the 260 tests establish

Start with the [282 reviewed proposals](../../held/README.md). Each current
hold still has its original proposal on a supported owner. In a diagnostic
copy withdraw one fact from each of the 260 spells together (249 mechanical
fields and 11 semantic roles). Restore all of them and require the original
Gold digest. This tests sensitivity to those assertions in the same shared
graph. It does not attribute causality to any one omission in isolation.

Restoring facts changed 12 first decisions. Six moved from unknown
consequence to grant binding (Compulsion, Contagion, the three Dominate
spells and Web). Revivify, Rope Trick, Silent Image, Stone Shape and
Transport via Plants moved from missing mechanics to unknown consequence.
Starry Wisp reached attack growth. The other 248 shared the same first
refusal. A stable stop can hide a dependency further along.

The separate static screen asks whether the prior occurrence overlay
can extend the existing owners without rewriting them. In order, 203
have different or additional roles, six have a single owner, 25 fail
the origin or root-field filter and 26 retain fields outside the wall
vocabulary. This screen predicts no direct fit. It cannot exclude a
different faithful graph representation. We reused the 62 earlier
area tests still in the held population. Only the six selected spells
received new detailed area proposals. Non-area spells kept their scope.

## Verification and reproduction

Use [the previous private environment](../README.md) with RulesIngestion
consumer a5b8074, RulesEngine cad05b9, DungeonOverMind e5a61b7f,
the pinned binary, Y/transfer17 with .gold and .compiled companions,
and a fresh private output directory J. From RulesIngestion run

    F=evals.semantic_lifting.srd_effects.composition.occurrences.transfer
    python -m "$F.study"
    for seed in 17 71
    do
        PYTHONHASHSEED=$seed python -m "$F.study" "$J/trial$seed"
        PYTHONHASHSEED=$seed python -m "$F.aliases" "$J/trial$seed" "$J/alias$seed"
    done
    cmp "$J/trial17" "$J/trial71"
    cmp "$J/alias17" "$J/alias71"

[Study](study.py) · [Transformations](graph.py) · [Main pins](plan.json) ·
[Two follow-up controls](aliases.py) · [Follow-up pins](aliases.json)

Each of four primary revisions and two follow-ups compiled all 339
identities normally and renamed. The restored graph matched 6746fadf.
All 78 earlier program and proof records matched exactly. They include
restricted Sunburst. Hideous Laughter remains partial without a program.
Restored, subscription and both follow-up revisions each replayed 105
earlier area cases, 20 timing and 39 wall cases including renamed runs,
plus 183 graph mutations. Other unchanged families retain earlier traces
by program equality. The gate rejected substituted compiler, engine,
binary, graph and binding pins. No inference, API costs or live changes.

| Run | Local receipt IDs for seeds 17 and 71 | Seconds | Matched report SHA-256 |
|---|---|---|---|
| Main | bfc2d84cfa39ecbbb2210bef / 8cfdc4138130f1630d4a845b | 22.80 / 26.74 | 424feee30c628ff8ff85af3afd426f52fa3f9edb75b891f3e8834096da045a2b |
| Field controls | 3655ef9db4dd254268799569 / 354159ddf78a91c2c966f70d | 20.87 / 20.75 | 41b5659c32e33a7e7799db2e8d6558aeaae9d0ee61d3b06e94dba4484b707aa9 |

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Refresh the shared catalog

Use the [current renderer instructions](../../area_composition/transfer/README.md#refresh-the-shared-catalog). The command below is historical at 1154e21.

Filter [the catalog](../../../catalog.csv) by kind spell and status held.
Each row has a tested_assertion owner path and a without_assertion_stop
(reader / reason). Compare it to reader and stop on the restored graph.
Use occurrence_screen for the structural filter only. single_area_stop
records the primary flat experiment. subscription_stop records the six
detailed treatments. alias_stop records the two isolated changes above,
relative to single_area_stop for Insect Plague and subscription_stop for
Cloudkill. Blank means untested in that comparison. The earlier entry,
full, area binding and detail probes remain historical. The authored
remaining column describes behavior beyond the measured first stop.

Use the same X and Y reports described in the [wall study](../README.md).
The existing renderer verifies every paired report and the restored Gold.
Run from the repository root after the two comparisons above.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    python -m "$M.catalog" "$Y/transfer17.gold" "$X/trial17" "$X/trial71" "$Y/transfer17" "$Y/transfer71" "$J/trial17" "$J/trial71" "$J/alias17" "$J/alias71" | cmp - evals/semantic_lifting/srd_effects/catalog.csv
