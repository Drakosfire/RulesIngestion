# H4 · One save can drive independent consequences

Historical freeze. Use the original revisions for these commands. [Current common execution and replay](../common/README.md).

**One offline action and one creature component transferred.** The two
candidates held before adding the bindings. In the final paired run only
the graph changed. Phantasmal Killer settled. Sunburst resolved its
creature consequences. Its full spell still holds on removing spell-created
darkness. No change to Buddy, the live catalog or the 339-spell denominator.

[Question and protocol](https://github.com/Drakosfire/DungeonOverMind/blob/7ed459d9/Research/preflight/srd-linked-outcomes.md)
· [Evidence and bindings](https://github.com/Drakosfire/DungeonOverMind/blob/7ed459d9/Docs/Plans/RulesGraph/H4-linked-evidence.md)
· [Compiler](../../../../../semantic_lifting/outcomes.py)
· [Rust probe](https://github.com/Drakosfire/RulesEngine/tree/8780641f/src/lifecycle/subscriptions/life/composition)
· [Oracle](../../../../../scripts/linked_cases.py)
· [Comparison](https://github.com/Drakosfire/RulesIngestion/blob/ee9f6f65/scripts/linked_transfer.py)
· [Pins](linked.json)

## What generalized

Reusing Blinded answers which checks and attacks change while it is
active. It cannot tell us whether the next successful save removes one
recipient, whether a failed retry deals damage or whether a successful
initial save halves damage. Those decisions have separate owners.

The compiler derives the entry save and recipient scope, optional
damage pool, optional timed grant, retry, repeat damage and audience.
It links them by role. One provider can satisfy multiple consumers.
A duplicate provider, missing input, unconsumed term or unrecognized
relationship prevents construction. The graph contains fields and
relationships. It supplies no instruction sequence. Rust still owns
the ordering of these particular operations.

| Program | First failed save | Later event |
| --- | --- | --- |
| Circle of Death, control | Damage only | No grant to expire |
| Color Spray, control | Blinded only | Ends at the end of the caster's next turn |
| Sunburst, creature component | Full shared damage and Blinded unless immune | Successful save removes only this recipient. Failure leaves the condition, with no new damage. Expires after ten rounds. |
| Phantasmal Killer | Psychic damage and disadvantage on attacks and ability checks | Failed save rolls the scaled pool again. Successful save, expiry or loss of concentration ends the cast. Only the recipient perceives the illusion. |

With a shared total of 23, one successful Sunburst save yielded 11 damage
and no blindness. Failure with blindness immunity still yielded 23 damage.
Removing the pool from a synthetic copy preserved the grant. Removing the
grant and its retry preserved damage. Those two isolation checks count
separately from transfer. The partial result only quotes cost. It cannot
return a settled cast or payment.

A fourth-level illusion dealt 7 on entry and another 14 on a failed retry,
leaving 19 of 40 HP. One slot was spent. Success on entry instead dealt 3
and left no active penalty. The probe also tested fifth and sixth levels,
including six fresh dice on a failed sixth-level retry. No Frightened
condition was inferred.

## Results and failed attempts

The four prepared examples were known during design. The final trial
tests whether the same frozen implementation can express the combinations.
It cannot estimate success on unseen spells. The two arms share the prior
[Blindness/Deafness graph](save_grants.md), controls and policy files.
The reviewed candidate overlay adds facts to three owners. It changes
neither the compiler nor the engine between arms.

* Seven earlier artifacts remained identical. Each arm repeated 63 legacy
  checks plus 16 accepted and 19 refused sensory cases and 18 omissions.
* Both new controls passed in each arm, including a higher slot. Both
  candidates held for incomplete ownership in A, even in component mode.
  B passed seven creature cases and seven illusion cases. It refused 14
  invalid or full Sunburst requests and eight invalid illusion requests.
  Two additional requests were refused on the new controls.
* Eleven malformed control graphs and 21 malformed candidate graphs held.
  Replacing action, effect, growth and sensory IDs with opaque identifiers
  preserved behavior. Reversing creature input order preserved the result.
  The probe runs each supplied batch twice and requires identical bytes.

| Registration | Receipt | Outcome |
| --- | --- | --- |
| Initial | 074701d2323e16dedbd59d61 | Stopped on an unhashable clock. Count structured clock providers directly. |
| v2 | e6ff2ae34481713e3b7df09b | A supplementary page locator was treated as a missing text unit. Retain the locator only alongside a verified passage on that page for every citing owner. |
| v3 | 15a746e6bbe85098219848ae | The audience omission silently compiled. Require explicit audience scope for fixed grants and an explicit repeat-damage decision where a retry and a pool coexist. |
| v4 | e5f4598ab1b691f99166a105 and 19d10b21fd841e114dcac617 | Passed both seeds. The Rust probe stayed fixed across all registrations. |

The omission failure matters most. Independent contributions make it
easy to interpret an incomplete description as a simpler valid action.
At a boundary with two possible behaviors, require positive evidence for
which one applies, including an explicit decision to do nothing. A digest
protects the reviewed artifact but cannot establish completeness of the
original reading.

## Reproduction

Use the repository revision containing this report and the exact private
inputs in the manifest. Set DUNGEON_RESEARCH_ROOT to DungeonOverMind
7ed459d9, RE to RulesEngine 8780641f, COMPOSE_BIN to its controls-feature
composition-probe and BB to the unchanged Buddy attack bundle directory.
GRAPH is the original foundation revision, BASE the five-control report
and REFERENCE the Invisibility transfer report. Use empty output paths.
The gate rejects drift, including a different binary build. Preserve
private inputs and receipts locally.

    python -m scripts.linked_transfer "$GRAPH" "$BASE" "$REFERENCE"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.linked_transfer "$GRAPH" "$BASE" "$REFERENCE" "$OUT/seed$seed"
    done
    cmp "$OUT/seed17" "$OUT/seed71"

| Digest | Value |
| --- | --- |
| Graph A | f265c0bc8d243d6cb37c6d2581e5d1baa5d90052c9f986ae8932cd9af9f9867b |
| Graph B | 80b3773b5ca19950d28d234e9cd3ec35f938fd6ace95f4399d6f301cdcd013ba |
| Report SHA-256 | c26f4772967b9215ba5945abc9a4527b2df03678a2e0cc1cccb67290728ce6d3 |

## Boundary

The common representation covers a single entry save, one pool and one
timed grant with optional end-of-turn retries. The legacy choice artifact
is adapted to the same consumers. Attack sequences, reactions and other
programs still have separate routes. No claim of arbitrary composition,
automatic extraction, general event scheduling or live admission.

The host supplies qualified actors, material eligibility, distances,
membership, visibility, immunity, dice, modifiers and ordered ordinary
turn boundaries. It must supply all events. Audience is a projected fact.
This probe does not implement visibility enforcement, world mutation,
spatial reasoning, persistent cross-cast concentration checks or dispel.
A caster taking damage while maintaining focus requires separate handling.
