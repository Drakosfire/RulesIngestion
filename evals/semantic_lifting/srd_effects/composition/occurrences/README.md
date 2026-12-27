# H4 · Occurrence bindings

[Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-occurrences.md) · [Maintained catalog](../../catalog.csv)

Wall of Thorns, SRD 5.2.1 p. 173. Start from the area transfer Gold
308915b5. The previous diagnostic overlay is a comparison, never a base.
Apply thorns.json to three existing owners before publication and reopen.
Source IDs must already support each owner. Preserve existing fields,
including the two movement events and the slot scaling on movement.
The appearance rule points to that same scaling provider. The two saves
have different damage types and separate frequency domains. The later
limit applies per affected creature and per actual turn, including another
actor's turn. A pass also consumes that opportunity. The spell's shape
belongs to the cast. Sight blocking and the fourfold cost are continuous.

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Consumer boundary

Area owners with a declared occurrence keep a closed inventory of their
mechanical fields. Each exposure consumes a trigger set, an explicit
frequency, an amount and a local or linked growth provider. A simultaneous
save must reference the shared distribution rule. Automatic damage must
be explicit. The step key is the digest of the normalized consequence,
independent of spell ID, owner spelling and edge order. Identical duplicate
terms are ambiguous. The compiled proof retains the original source nodes
and used links. The area still consumes one activation and one interval.
Existing single-exposure programs retain their exact schema and hashes.

## Control result

RulesIngestion 9422d3a and RulesEngine cad05b9. The first registered
execution failed on case 0. Straight wall geometry supplied height_feet
but the engine asked for height. Ring-only synthetic tests missed it.
[Fix and regression](https://github.com/Drakosfire/RulesEngine/pull/69).
Rebuilt, registered the corrected pins and reran the full cohort before
transfer. No change to the expected outcomes.

Seeds 17 and 71 gave identical Gold, programs and report
3924c2bfc2aa9c2cf7730f9d07dd5dfa08b858b26fe1054e53e719d15d0ef9b4
(receipts 8a63484254050020165d5582 and a28cdfd0c692ababb3d6ba1d).
339 roots, 76 existing program records unchanged, one new program.
105 earlier area cases and 20 timing cases retained their traces.
31 missing or unknown mechanical field probes rejected. All six positive
and thirteen refused control requests also ran with renamed identities.

One 21-point roll yielded 10 after a pass. A different creature failed,
resisted Piercing and absorbed two temporary HP, losing eight HP. Reverse
order matched those assertions. On a new turn a creature entering and
passing its save took ten Slashing damage, paid nothing more at that
turn end, then took 21 at the next end. The same elapsed tick can contain
multiple turns. A slot-nine ring tested both ten-die pools, sight,
movement, zero HP and removal. The complete inputs and expected fields
are in controls.json. No case reads the catalog.

## Frozen transfer and full audit

**77 complete offline, two partial, 260 held across 339 SRD 5.2.1 spells.**
Use the [single catalog](../../catalog.csv) for current coverage, including
actions and abilities. These findings describe this experiment. Two
complete spells were added to the prior 75. Of the 78 program records,
Sunburst still has a restricted program. Hideous Laughter is the second
partial and still lacks target binding.

[Transfer facts](more.json) · [Independent cases](additional-cases.json) ·
[Exact freeze](transfer.json) · [Receipt](receipt.json)

After the control, only the graph assertions and new observations varied.
Wall of Fire (p. 172) uses its existing shape, initial and later owners.
The initial Dexterity saves share one 5d8 Fire roll. A 15-point roll
costs 15 or seven HP. Later, the first entry on a turn and ending the
creature's own turn inside each dealt 15 with no save. Re-entry alone
did nothing. Treat the two phrasings of ending inside as one occurrence.
Unlike Thorns, the text has no later once-per-turn save limit. For an
outside turn end, the chosen side at ten feet triggered damage. Eleven
feet and the cold side did not. The ring example used slot five for
both pools. Five settled and fifteen invalid requests held atomically,
including a spurious save. No handoff to a spell-specific evaluator.

Weird (p. 174) remained held. The graph already distinguishes an initial
10d10 Psychic pool from a 5d10 retry. Qualifying initial rounding and
linking the condition definition moved the first refusal from
**rounding role** to **incomplete sense policy** on both identities.
The [grant reader](../../../../../semantic_lifting/save_grant.py)
checks sight or hearing loss there. Frightened instead requires a
fear source, disadvantage on checks and attacks while it is in sight,
and a restriction on willing approach. It is not a sensory loss.
The [outcome linker](../../../../../semantic_lifting/outcomes.py)
also only links a retry to the same pool or none. That second limit
is from code inspection, not a second runtime measurement. Preserve
the caster's choices within the sphere, recipient-specific success,
lifetime and immunity. The sphere selects targets once. It cannot
stand in for a continuing area that triggers on entry. No Weird
request was scored as a success or sent to Rust.

The [runner](study.py) recompiles all 339 roots with ordinary and opaque
IDs. It checks all 76 original records byte for byte, preserves unrelated
first stops, exercises ten earlier areas and timing, and checks unchanged
Thorns traces. Older unaffected families retain their prior evidence by
program equality. There were 62 rejected field mutations across the two
walls in addition to 121 earlier area mutations. The two seeds returned
the same graph, compiled file and report. Receipts 234e4833df63f19e520673c9
and aabb4b43972fdf9cc0954c48, report SHA-256
c586c1fec547f1769e7e0c52b47c2aa6f0ef632e7d3ce394bc1d1fe1eb0d296c.
An altered engine digest failed both preflights.

These were selected controls. Automatic damage and side distance were
anticipated in development. This shows reuse through new graph facts
on one other wall. It gives no estimate for the remaining 260. The host
supplies legal membership, turns, elapsed rounds, physical crossings,
distance, saves and dice. Sight is a crossing query and movement is
priced inside the wall. Concentration termination is an observed event
or source loss. This isolated replay does not orchestrate follow-up
concentration rolls across casts, calculate geometry or enable Buddy.

## Reproduce

[Current catalog refresh](../area_composition/transfer/README.md#refresh-the-shared-catalog). The command below uses the historical renderer at a5b8074.

Use the [previous environment and evidence](../reconcile/README.md).
Keep Z/transfer17 and its .gold and .compiled files, and the matched
reconciliation reports X/trial17 and X/trial71. Export OM, RE, BB, T,
P, Z, X and a fresh private output directory Y. Set DUNGEON_RESEARCH_ROOT
to OM. Use the registered binary at Y/target/debug/composition-probe
(RulesEngine cad05b9, cargo build --locked --features controls --bin
composition-probe with CARGO_TARGET_DIR set to Y/target). Both the actual
binary hash and source pins must match. A different build needs a new
reviewed registration. Run from RulesIngestion with the registered
[control](proof.json) and transfer plans and DungeonOverMind 801897e8.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    N=evals.semantic_lifting.srd_effects.composition.occurrences
    for stage in proof transfer
    do
        python -m "$N.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$N.study" "$stage" "$Y/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$Y/${stage}17$ext" "$Y/${stage}71$ext"
        done
    done
    python -m "$M.catalog" "$Y/transfer17.gold" "$X/trial17" "$X/trial71" "$Y/transfer17" "$Y/transfer71" | cmp - evals/semantic_lifting/srd_effects/catalog.csv

The [same renderer](../reconcile/catalog.py) binds both paired reports
and verifies the latest Gold digest. Only three rows changed. Historical
binding and detail columns retain the previous probes. Use status, reader,
stop, remaining and evidence hashes for the current decision. The public
catalog checks in tests/semantic_lifting/test_h4_catalog.py require no
private materials.
