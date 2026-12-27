# H4 · Composable attack resolution

Historical freeze. Use the original revisions for these commands. [Current common execution and replay](../common/README.md).

**Vampiric Touch transferred offline.** The earlier [frozen 35](../remaining/review.md#vampiric-touch)
stopped at Self range. Here one paid cast makes a melee spell attack,
recovers HP from the allocated damage and allows a further attack on later
caster turns. All three operate on one private actor snapshot. No inference,
spell-specific evaluator or Buddy change.

[Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/7f8b2bed/Research/preflight/srd-attack-links.md)
· [Source review and graph deltas](https://github.com/Drakosfire/DungeonOverMind/blob/c8ec67ad/Docs/Plans/RulesGraph/H4-attack-evidence.md)
· [Linker](../../../../../semantic_lifting/action_links.py)
· [Rust](https://github.com/Drakosfire/RulesEngine/blob/3c52465b/src/lifecycle/subscriptions/life/composition/actions.rs)
· [Oracle](../../../../../scripts/action_link_cases.py)
· [Runner](https://github.com/Drakosfire/RulesIngestion/blob/ee9f6f65/scripts/action_link_transfer.py)
· [Pins](action_links.json)

## What was already there

The attack reader had natural exceptions, critical policy and independent
growth for dice and target count. The next-roll reader bound a beneficiary
and deadline. The [save comparison](linked.md) supplied shared pools, timed
conditions, independent retries and recovery of source identity. The
original Ice Knife probe already burst on a miss. All of these are controls.

The new program links an attack, a save or both. If both occur, a
relationship must establish the dependency. For Ice Knife the save waits
for resolution of the attack, regardless of success. Each result passes
the recipient and consequences into the same settlement function. The
attack provides hit and critical flags. A save supplies its own successful
or failed outcome and share of a pool. The common consumer uses existing
allocation and life rules. A recovery can read that allocation. The
same next-roll machinery spends a matching modifier once.

The graph already owned the test spell's dice, growth, healing divisor,
repeat action and concentration duration. We manually added attack
ownership, procedure, rounding, damage type, recovery basis, beneficiary
and retargeting scope. Self identifies the origin. Reach constrains the
recipient separately. The compiler and evaluator were developed knowing
this example. The frozen test establishes that the bindings suffice for
this implementation. It cannot establish automatic discovery or success
on unseen spells.

## Evidence

The original linked save result reproduced byte-for-byte, including its
legacy controls and omissions. Reopening both new arms and compiling all
339 spell IDs produced these counts. This is a route-specific scan.
Absence of an entry here cannot revoke a program on another route.

| New representation | A | B |
| --- | ---: | ---: |
| Full programs for supplied creature facts | 8 | 9 |
| Component only, Sunburst | 1 | 1 |
| No linked entry | 330 | 329 |

Both arms executed the four prior linked save examples through the new
representation. The previous seven artifacts also keep their historical
replays. The five attack controls passed 15 accepted and 18 refused cases
in each arm. No retained program, outcome or hold reason changed.

| Attack control | What the independent cases verified |
| --- | --- |
| Fire Bolt | AC tie, natural miss, critical doubling of scaled dice only, range and malformed inputs |
| Eldritch Blast | Independent targets, repeated damage on one actor, explicit order and count |
| Scorching Ray | Three or four attacks at slots two or three, one payment, insufficient resources refused |
| Guiding Bolt | Hit-only grant, unrelated rolls, first use, cancellation and deadline |
| Ice Knife | One center, membership order, saves on misses, critical limited to direct dice |

**One gain.** A held Vampiric Touch. B passed 11 valid requests and refused
14 invalid requests. Removing or corrupting bindings, evidence or ownership
caused all 17 malformed graphs to hold. All six attack identities and their
rule IDs were replaced with opaque values and reproduced the same programs
and case results. No handler inspects a spell name.

A caster at 18 HP deals 13 Necrotic damage and reaches 24 HP. Resistance
reduces 13 to 6 and the caster gains 3. Immunity grants zero. Temporary HP
can absorb all 13 while the caster still gains 6. At 39 of 40 HP only 1
is restored. One sequence attacked B, then C, then B, finishing at 36 HP
for the caster and 14 for B. Reuse retained the original slot. Expiry,
lost concentration, an unavailable action, a wrong actor and a second
activation on the same turn all prevented further use.

Two separate synthetic edits tested coupling. A failed save supplied
recovery and a one-use modifier while a successful save supplied neither.
A different attack repeated without healing. These checks supply no
additional spell credit.

## Reproduce

Use RulesIngestion at the revision containing this runner, DungeonOverMind
c8ec67ad as DUNGEON_RESEARCH_ROOT and RulesEngine 3c52465b as RE.
Set COMPOSE_BIN to the pinned controls-feature composition-probe and BB
to the policy directory used in the linked comparison. GRAPH, BASE and
REFERENCE are the same three private inputs described in [linked.md](linked.md).
LINKED is the saved v4 report, SHA-256 beginning c26f4772967b. The plan
pins exact bytes including the binary and scripts. Preserve receipts
locally. Use new output paths.

    python -m scripts.action_link_transfer "$GRAPH" "$BASE" "$REFERENCE" "$LINKED"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.action_link_transfer "$GRAPH" "$BASE" "$REFERENCE" "$LINKED" "$OUT/attack$seed"
    done
    cmp "$OUT/attack17" "$OUT/attack71"

Both runs used one registration. Seed 17 receipt
07caf55b749c896ca6dcce95 took 22.079 s. Seed 71 receipt
d50a04624c6875ddcd82f093 took 21.974 s. These are complete offline
comparisons including repeated subprocesses and the historical replay.
Neither measures live casting latency. No provider calls or cost.

| Identity | Digest |
| --- | --- |
| A | 785a2160844553c7ca4c660c5568a687959d85385924c0f6f9cc2ac5b40eb618 |
| B | 2db0b44ab09596f9400a0e3e153545c0169203ee5b2af7ded534ec4b0b98e5c0 |
| Report SHA-256 | e78bede902d0cb4a22d17ba8cd12238d30d133d58a2d59b57a6d6eaebb645332 |

## Remaining boundaries

Keep the earlier attack factory for its live permissions, selections,
modifier stack, class features and object-specific restrictions. Keep
the legacy composition reader as a parity control. The duplicated
attack procedure extraction has been removed. The old instantaneous
attack loop can retire only after all its callers and receipts migrate.

This path supports ordered qualified creature strikes, one dependent
centered burst and isolated linked saves. The host supplies admissible
actions, reach, membership, target facts, effective AC and attack bonus,
adjudicated d20 faces, fresh damage dice and complete ordinary turn
boundaries. It must resolve interruptions between attacks. The probe
assumes a living caster and at most one later activation per round. It
does not supply object ignition, environment effects, reaction windows,
unbounded branching, arbitrary grant scheduling, allocation across
independent casts or persistence. Full Sunburst still needs a dispel.
