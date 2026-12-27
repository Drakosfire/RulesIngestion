# H4 · Moving area sources

[Goal](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-source-motion.md) · [Previous trials](../area_composition/transfer/README.md) · [Single catalog](../../catalog.csv)

Start at Gold 91631888. The [projection](graph.py) reuses the previously
reviewed whole treatment. Never use the stationary omission as a parent.
Resolve the motion and damage owners by their native links, retain their
citations and bind both to the same source. Keep direction authority on
the motion owner. The shared movable-range policy applies after placement.
The caster chooses the direction away for Incendiary Cloud. The damage
owner binds appearance, source crossing, entry and turn end together.

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Incendiary Cloud

The [control plan](control-plan.json) binds the compiler, engine, probe,
policies, both oracles and previous private evidence. The [receipt](control-receipt.json)
is 245bfa07. This control adds one program to the earlier 79. The usable
comparison starts from the executable graph. No incomplete stationary
program is imported.

The area port carries an optional motion instruction. On a later active
caster turn the first observed event must be that actor's turn start
even if the caster stands outside. Attach one motion observation with
feet, whether the move is away, the chosen direction when authorized,
ordered groups of crossed actors, and the final members with full or
partial coverage. An empty crossing list is meaningful. A retained
member has no crossing. A creature can cross and finish outside. Reject
a new member without a crossing, duplicate observations and extra answers.

Rust infers the subscription from the observation. Each simultaneous
group shares one damage roll, with separate saves. Subsequent groups
have new rolls. Crossing uses the same per-creature charge as appearance,
entry and turn end. A successful save spends the opportunity. Motion
does not spend a slot or charge actor travel. Release on expiry, wind
or focus loss prevents later instructions. Invalid replays return a hold
without publishing partial state.

The host supplies ordered actor turns, direction relative to the caster,
observed crossings, their simultaneity and final coverage. The engine
cannot detect omitted turns or unreported pass-throughs, infer geometry,
or verify a chosen bearing against a map. This is one cast in an offline
replay. Future host integration must supply those observations.

## Cloudkill transfer and findings

The [only additional graph input](transfer.json) selects the native
fog motion and damage owners. The [transfer plan](transfer-plan.json)
pins the control graph, compiled rows and report. All previous pins
match, including compiler 8bf8b4e7, engine 91bedff8, probe 04249365,
bundle 4bb75bc0, projection and both sets of expected results. Both
cloud treatments had already been authored for the 259-hold study.
This tests reuse of that evidence and the new execution contract.
It does not test automatic extraction or arbitrary moving areas.

Both sources advance 10 feet away at later caster turn starts. Cloudkill
prescribes the direction. Supplying a caster choice there is invalid.
Its Constitution save and 5d8 Poison at level 5 grow to 6d8 at level 6.
Incendiary Cloud requires the choice and retains 10d8 Fire with a
Dexterity save. No spell identifier dispatches the behavior.

The key distinction is a crossing versus final occupancy. In the shared
roll example the cloud sweeps over A and B, leaving only B inside.
A fails, B saves. With an 11-point Cloudkill roll the actors lose 11 and
5 HP respectively, even when their input order is reversed. B's ongoing
coverage survives. A still spent its opportunity this turn. Computing
just the difference between two membership lists would miss A.

The [final receipt](transfer-receipt.json) adds a second complete spell.
Of 339, 80 are complete, two partial and 257 held. The 81 programs include
restricted Sunburst. Hideous Laughter still lacks binding. Both stages
preserved all earlier program bytes and proofs and unrelated stops.
The two new suites each cover 18 earlier requests plus 41 additional
requests. Each settles 20 and rejects 39, also with opaque identities.
Together with 195 earlier requests that gives 313 replay cases. The
final comparison rejected 221 previous graph mutations and 57 for these
two sources. Eight pin substitutions were rejected per stage. Both
registered stages passed on the first scored pair. Neither uses inference.

| Stage | Registered runs, seeds 17 and 71 | Seconds | Peak KiB | Gold | Report |
|---|---|---|---|---|---|
| Incendiary Cloud | e209dbefcb46cee9445dce33 / feb0e6135646473314398e7c | 7.52 / 7.35 | 513708 | 764514be | 245bfa07 |
| Cloudkill | b63d4e6fc4d19e857354af59 / 9396223eabbe34a6259b08df | 7.61 / 7.91 | 514624 | d4292ebe | 1ef54432 |

## Reproduce privately

Use the [earlier environment](../area_composition/transfer/README.md)
including its original Q transfer files and U trial17 and motion17.
Export OM, RE, BB, T, P, Z, X, Y, J, Q, U, DUNGEON_RESEARCH_ROOT and
I, a fresh private output directory. Use RulesIngestion compiler 79fa21a
with this study, RulesEngine 248b097 and DungeonOverMind f9bc597e.
Keep the registered binaries. Changed builds require fresh registration.
Build in RulesEngine. Run the paired study in RulesIngestion. Keep raw
Gold, programs and source evidence private.

    CARGO_TARGET_DIR="$I/target" cargo build --locked --offline --features controls --bin composition-probe

    B=evals.semantic_lifting.srd_effects.composition.clouds
    for stage in control transfer
    do
        python -m "$B.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$B.study" "$stage" "$I/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$I/${stage}17$ext" "$I/${stage}71$ext"
        done
    done

## Refresh the shared catalog

[Current replay and refresh](../linked/README.md#refresh-the-shared-catalog). The following command is historical at 2f73ae6.

Use the [single catalog](../../catalog.csv). Filter kind to spell and
use status for current coverage. Historical area fields describe the
[259 probes](../area_composition/transfer/README.md#refresh-the-shared-catalog).
The stationary fragments remain diagnostic. The current program and
trace digests come from the complete moving casts. Only the two cloud
rows changed among 1,750 records. Both prior and new paired reports
are required. Run from RulesIngestion with the retained private paths.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    python -m "$M.catalog" "$Y/transfer17.gold" "$X/trial17" "$X/trial71" "$Y/transfer17" "$Y/transfer71" "$J/trial17" "$J/trial71" "$J/alias17" "$J/alias71" "$Q/control17" "$Q/control71" "$Q/transfer17" "$Q/transfer71" "$Q/transfer17.gold" "$U/trial17" "$U/trial71" "$U/motion17" "$U/motion71" "$I/control17" "$I/control71" "$I/transfer17" "$I/transfer71" "$I/transfer17.gold" | cmp - evals/semantic_lifting/srd_effects/catalog.csv
