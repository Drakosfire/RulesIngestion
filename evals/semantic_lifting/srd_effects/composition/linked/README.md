# H4 · Composable combat mechanics

[Final convergence](#final-convergence) · [Goal and decision gates](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-linked-effects.md) · [Single catalog](../../catalog.csv) · [Baseline](../clouds/README.md)

## Hit discovery

Start from d4292ebe. The prior [timing study](../areas/RESULTS.md)
recognized an immediate hit as eligibility for a Bonus Action.
The [attack comparison](../common/README.md) and contribution observers
already handle attack rolls, short grants, release and incoming damage.
The missing relationship ties additional damage to the same observed
attack. Bind attack ownership, target, timing and critical dice separately.
Do not reroll an observed hit or respend a slot on a later event.

Include incoming attacks, misses and conditional roll contexts in the
transfer screen. A first refusal need not identify the final missing
rule. Keep each review in the maintained catalog. Freeze the compiler,
engine, tests and projection before adding the transfer population.

## Hit result

**Two controls and two graph-only transfers.** Across 339 roots there
are 84 complete spells, two partial and 253 held. The 85 programs include
restricted Sunburst. Preserve Hideous Laughter as partial. Start later work
at baeba90b with RulesEngine 7939bb8. Use RulesIngestion 9b51cba for the compiler with the study
in this directory. The [hit control](hit-plan.json) and [transfer](hit-transfer-plan.json)
freeze the same compiler, Rust, executable, policies, fixtures and projection.

The broad attack screen searched supported owner text and prior obligations
on every remaining hold. It includes attack restrictions and incoming
contexts to avoid silently excluding consumers. Of 43 candidates, 41
stayed held. These are tested dependencies and adjacent cases, not an
estimate of 43 additional damage spells. All 339 roots are recompiled.

* Divine Favor listens to weapon hits by its caster. A miss, an unarmed
  hit and another actor's attack contribute nothing. Each qualifying hit
  retains its own identity. Divine Smite consumes a qualifying prior event
  once. Type and slot dice participate in the critical pool.
* Searing Smite reused the damage pool at the start of the victim's turn
  before a save. The later damage does not inherit a critical multiplier.
  Ensnaring Strike used the shared Restrained definition, size advantage,
  per-turn damage and an assisted action against the caster's DC.
* The graph treatment identifies existing owners and binds dice and
  release policies by field meaning. The retry, save and escape terms
  and cases were anticipated before freezing. These are known transfers,
  not blind generalization. Observed attack outcomes, critical status,
  actors, type, rolls and reach are host inputs. The replay accounts for
  the additional damage only. It does not reconstruct the base attack.
* Hex and Hunter’s Mark need a transferable recipient and scoped checks.
  Shining Smite combines damage with light and Invisible suppression.
  Conjure Minor Elementals still needs observed moving membership, a
  per-attack type choice and enemy ground costs. Keep the actual first
  refusal distinct from each deeper review.

All 81 prior records, 313 older requests and 278 older graph mutations
survived. The four new programs passed 19 positive and 38 negative
requests under ordinary and opaque identities. 41 mutations failed
closed. Both seed pairs produced identical projections, reports and
compiled rows. Eight pin substitutions failed per stage. No paid calls.

The first control (7c0955822c5dcb8a587384fe / 4affd6895f41f6f751cfee9f)
took 7.64 / 7.81 s. Transfer 4e37d21e7d777e37640cd02b stopped at
Ensnaring Strike case 0 after 8.05 s. The fixture sent a turn-zero
attack after turn one. Move the observation to turn two. Both revised
arms were registered again. The first report reproduced exactly.

| Stage | Receipts for seeds 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---|---|
| Hit | a186054a69e0a1d1f1eaef6f / 8b4d706942d69934c081f148 | 7.92 / 7.72 | 512956 | ef4b2d15 |
| Transfer | 5d0f5bf572de05d517bfead5 / 3f99ea5429c3327ba4e6257b | 8.28 / 8.17 | 515944 | 1f4a2868 |

## Replay privately

Start with the [moving area environment](../clouds/README.md#reproduce-privately)
and retain its I directory and outputs. Export R for private linked
artifacts. Keep stage outputs as the next reference. Preserve registered
source and executable hashes. Each stage uses its original study revision
and matching probe. Different builds need new registration. Build in
RulesEngine and run the rest in RulesIngestion with DungeonOverMind
registrations available.

    CARGO_TARGET_DIR="$R/target" cargo build --locked --offline --features controls --bin composition-probe

    A=evals.semantic_lifting.srd_effects.composition.linked
    for stage in hit hit-transfer
    do
        python -m "$A.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$A.study" "$stage" "$R/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$R/${stage}17$ext" "$R/${stage}71$ext"
        done
    done

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Refresh the shared catalog

First [replay source ownership](../foundations/definitions/README.md)
and export `SRD_DEFINITION_GOLD="$OUT/17/projection.gold"`. Then
[replay creature components](../foundations/components/README.md)
and export `SRD_COMPONENT_GOLD="$OUT/cc17/projection.gold"`. These
steps retain the earlier execution verdicts. Finally
[verify class features](../foundations/class_features/README.md)
and export `SRD_FEATURE_GOLD="$OUT/feature17/projection.gold"`. Follow
[locator recovery](../foundations/source_locators/README.md) and export
`SRD_LOCATOR_GOLD="$OUT/sl17/projection.gold"`. Follow the
[entry comparison](../foundations/rank_entry/README.md) and export
`SRD_ENTRY_GOLD="$OUT/et17/projection.gold"`.

The renderer attaches the [isolated Buddy comparison](../foundations/host_coverage/README.md)
and [equipment comparison](../foundations/equipment_host/README.md)
before checking the [remaining providers](../foundations/action_host/README.md).
Read `buddy_evidence` at its stated scope. A funding event, observed
form or item definition cannot establish full execution.
Weapon rows separate confirmed delivery modes from the selected
property. Gear rows distinguish a definition from observed restoration.
In spell rows, `buddy_route` records shared or separately funded
presence. Other flows were outside this comparison. `buddy_evidence`
lists sources that reached an in-memory save through the common handler.
A blank cell is unproved. Never treat this as live or exhaustive coverage.

Use the [single catalog](../../catalog.csv) for all actions, abilities and
spells. Filter by kind and status. For held rows, basis retains earlier
reviews plus the measured refusal for each attempted phase. A refusal is
a boundary of that treatment. Read remaining for independent requirements.
Use the digest-pinned paired reports and latest private Gold alongside all
[earlier comparison inputs](../clouds/README.md#refresh-the-shared-catalog).
The renderer verifies every report pair. Run from RulesIngestion.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    python -m "$M.catalog" "$Y/transfer17.gold" "$X/trial17" "$X/trial71" "$Y/transfer17" "$Y/transfer71" "$J/trial17" "$J/trial71" "$J/alias17" "$J/alias71" "$Q/control17" "$Q/control71" "$Q/transfer17" "$Q/transfer71" "$Q/transfer17.gold" "$U/trial17" "$U/trial71" "$U/motion17" "$U/motion71" "$I/control17" "$I/control71" "$I/transfer17" "$I/transfer71" "$I/transfer17.gold" "$R" | cmp - evals/semantic_lifting/srd_effects/catalog.csv

## Granted action result

**Two controls and three graph-only transfers.** At 1eccb567 the 339
decisions are 89 complete, two partial, 248 held. Use compiler 73c66ca
and RulesEngine d706302 with DungeonOverMind 1d7e6cda. Reuse the paired
instructions with stages grant and grant-transfer after the two hit
stages. Use the hit study at 25a74f1 and its original compiler and probe
for the earlier pair. Keep each exact build in private storage.

The existing repeat port required the caster, an attack and a Magic
action. Preserve it for earlier programs. Independent activation costs
now use the common source event cursor and action factory grant. The
source owns the slot, DC, original choice and concentration. The bearer
owns later action opportunities. The observed turn, reach, point, storm
at creation, creatures in the shape, legal action availability, attack
modifier and AC come from the host. No map simulation or live activation.

* Dragon’s Breath issues a grant to a willing recipient without an
  initial attack. Call Lightning pays once for an initial strike and
  later actions. The cloud and strike have independent radius owners.
* Spiritual Weapon has a sparse repeat flag. Its already cited owner
  supplied creation, reach, dice and movement in the reviewed Gold
  supplement. Hex and Hunter’s Mark use the previous hit subscription
  together with scoped check modifiers and transfer after a drop.
  Preserve the distinct later-turn rule for Hex.
* A broad action and repeat screen over supported units and prior
  obligations attempted 110 holds, including indirect dependencies.
  The three transfers were anticipated by the vocabulary and oracles.
  107 stayed held. Arcane Sword stopped at invalid quantity. The dice
  helper caps a count at 100 and was incorrectly reused for a 250 GP
  item. Retain this failed decision. Price and dice have different units.
  Moonbeam still lacks complete area evidence for the shape-change rule.
  Eyebite needs choice history, Heat Metal needs object contact, and
  light-bearing actions need an emission owner as well as their actions.

Across all nine linked programs the paired replay checked 41 successes,
83 atomic refusals and 119 graph mutations in addition to the earlier
313 cases and 278 mutations. All earlier program bytes and proofs
matched. Eight input substitutions were rejected per arm. Zero model calls.

| Stage | Seeds 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---|---|
| Grant | 50f2d6198dab76c071873c88 / 7330d6e341ed4a2cff67471d | 8.05 / 7.86 | 515188 | 8174c80b |
| Transfer | 04b6b733579b7df506759bb6 / bb556da4bf9501523d481913 | 8.82 / 8.73 | 519512 | f6a0b736 |

## Illumination result

**Two controls and four graph-only transfers.** 95 complete, two
partial and 242 held. At 81749c83 all 90 earlier program records and
proofs matched. Use compiler bd9ab87, engine edd0ab3 and registrations
049a9590. Run light and light-transfer after grant-transfer at 1f15f22.

Light binds a colored, coverable object with a size and carrier policy.
Continual Flame consumes its priced material once. Permanent duration
survives the normal clock and quenching. Cover blocks an emission without
ending the source. The body and units describe object light. The host
reports distance from each emitter, cover, active third-party sources,
actual overlap, observer sight and whether this point is within the
observer's Darkvision. RulesEngine applies the supplied sense policy.
It neither reconstructs space nor determines sight from a map.

The visibility screen included 47 candidates. Daylight and Darkness
distinguish point and object origins, magical levels and permanent dispel
from cover. Faerie Fire checks objects and creatures independently and
preserves underlying Invisible sources. Produce Flame combines the
emitter with a granted action. The choices and oracle were frozen
before transfer. An unconsumed qualified growth key still held Shining
Smite. Keep Starry Wisp held for attack and timed emission ownership.
These are bounded single-cast replays with observations of other sources.
An emission sample is not a global adjudication of every visibility rule.

Across the fifteen linked spells both seeds agreed on 64 positive and
120 negative requests and 196 new graph mutations, in addition to the
earlier 313 cases and 278 mutations. Both gates rejected eight pin
substitutions. No model calls.

| Stage | Seeds 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---|---|
| Light | 7fbf224ae6bf77723aed9624 / 985490e7cc5ea106b5fdaf77 | 7.60 / 7.66 | 520168 | deb5e991 |
| Transfer | 7dab480436c2d89135770594 / 2c265deb6e9cdeb45ac7760e | 8.11 / 8.09 | 521636 | 3f540b66 |

## Final convergence

**97 complete, two partial and 240 held across 339.** We added six
controls and eleven spells through Gold changes with frozen consumers.
The starting audit had 80 complete. Of the 98 executable records, the
restricted Sunburst program remains partial. Hideous Laughter still
lacks a complete binding. Neither contributes to the gain.

| Frozen comparison | Screened | Newly complete |
|---|---:|---|
| Hit | 43 | Searing Smite, Ensnaring Strike |
| Grant | 110 | Spiritual Weapon, Hex, Hunter’s Mark |
| Light | 47 | Darkness, Daylight, Faerie Fire, Produce Flame |
| Material policy | 242 | Arcane Sword |
| Typed growth | 241 | Shining Smite |

Screens overlap. The first three use broad evidence and obligation
matches, including adjacent rules. The last two revisit every hold,
including cases outside those screens. Each comparison compiled all 339
roots. We measured transfer against the shared executable representation
and the existing Rust probe. The fixtures and vocabulary anticipated
these cases. The results establish bounded transfer, not performance on
unseen families or admission to live Combat.

* A priced material is an eligibility fact. Arcane Sword retained the
  250 GP requirement without consuming the component or treating its price
  as a die count. The same cast supports the initial attack and the later
  action with movement. Check ownership before adding another action type.
* Shining Smite already had the hit, critical dice, release, illumination
  and restoration relationships. The growth term repeated the damage
  type. Only rename a growth field if the same owner supplies a matching
  base die and damage type and has no competing destination. The sole
  edit was extra_radiant_d6_per_slot to extra_d6_per_slot. Preserve the
  value, source and type. The frozen cases exercise upcasting, critical
  damage, suppression and restoration of the independent Invisible source.
* The first growth run (4601ad82a49d44b9d585b60c, 5.56 s) stopped when
  in-memory tuples compared unequal to arrays read back from JSON. We
  registered the corrected comparison and reran both seeds. Compare
  canonical serialized records, including proofs. Keep the engine fixed.
* The 723 extra checks isolate each of the three readers on the 241
  remaining inputs. They report the earliest refusal in each route.
  They do not simulate 723 casts or prove that a single reported fix
  would complete a spell. Read the maintained catalog's remaining field
  alongside those diagnostics. A missing observation, choice, cost,
  lifetime or consequence keeps the whole action held.

Both seeds reproduced identical Gold, compiled records and reports.
All 81 original records and proofs survived. The linked suites retained
71 positive cases, 134 atomic refusals and 219 rejected mutations.
Together with the prior 313 cases and 278 mutations that is 518 cases
and 497 mutation checks per seed. Ordinary and opaque identities agreed.
Each stage refused eight pin substitutions. The host supplies ordered
events, actors, resources and spatial observations. No inference calls,
map reconstruction or H5 changes were part of these comparisons.

| Stage | Seeds 17 and 71 | Seconds | Peak KiB | Graph | Report |
|---|---|---|---:|---|---|
| Material | 82f026294be7b01efc4ede35 / b1127f6d6291a5026a9d6ea4 | 8.06 / 8.55 | 525464 | 46bdce76 | ac72e621 |
| Growth | bf456643b30e10375a6119bf / e1d7e8a1c2d87f203b01d830 | 7.89 / 7.74 | 524688 | 468ed4ba | 80424101 |

### Reproduce the final pair

Use the [private replay instructions](#replay-privately) in order.
The three comparison revisions are recorded below. Keep each output
for the next stage. Use the final registrations at 5222fe0f and the
unchanged light probe for convergence. Run the same loop once with
stage light-convergence-transfer. Then run the Gold edit and compare
the paired outputs before refreshing the catalog.

| Phase | RulesIngestion | RulesEngine | DungeonOverMind |
|---|---|---|---|
| Hit | 25a74f1 | 7939bb8 | ac9fa7d5 |
| Grant | 1f15f22 | d706302 | 1d7e6cda |
| Light | a75369e | edd0ab3 | 049a9590 |

    python -m "$A.convergence.growth"
    for seed in 17 71
    do
        PYTHONHASHSEED=$seed python -m "$A.convergence.growth" "$R/growth$seed"
    done
    for ext in '' .gold .compiled
    do
        cmp "$R/growth17$ext" "$R/growth71$ext"
    done
