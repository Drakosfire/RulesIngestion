# H4 · Independent area composition

[Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-area-composition.md) · [Single catalog](../../catalog.csv) · [Previous frozen comparison](../occurrences/transfer/README.md)

## Gold ownership

The [control](control.json) uses the [existing additive projector](../occurrences/overlay.py)
on the reopened wall revision 6746fadf. Its two Rule owners, supported
by three original evidence units, retain their audience, delivery,
properties, trigger names, limit, slot and dice fields. The area already
references the damage owner, Sphere, Difficult Terrain and Lightly Obscured.
Qualify the shared perception rule for that last property. Its evidence
d6436d2e supplies the check, sense and penalty, and the glossary clarifies
that the perceived subject is in the obscured space. No penalty is
attached directly to a spell or every occupant.

The damage owner references the shared distribution, half-on-success,
save, amount and slot definitions. The cast has one lifetime. The damage
rule has one frequency limit across three events. Graph assertions carry
no executable program, example rolls or expected answer.

Mechanical facts adapted from the System Reference Document 5.2.1 p. 143
by Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Control result

The [plan](control-plan.json) binds the [cases](control-cases.json),
compiler, Rust, binary, bundle, parent Gold and comparison. The
[aggregate](control-receipt.json) is fdef5b79, from receipts
d512f2d44a96e10753fa4cee and 246d4d6ec6e41958e22bbc44.
The two hash seeds matched byte for byte across projections, compiled
rows, stops and aggregate. Runs took 7.73 and 8.87 s, peak 512216 KiB.
An earlier run 7f5e6dead0d90bd3e4cf6562 stopped at case 15. We expected
an unprepared flag to veto an otherwise authorized ordinary cast.
Activation checks preparation separately for rituals. We replaced that
negative input with ineligibility, re-registered the fixture and repeated
both seeds. Neither consumer changed to fit that expectation.

All 339 spell roots were compiled again, including under opaque names.
78 prior programs, proofs, all other stops and 164 prior behavior and
timing checks matched. 209 graph mutations were refused. One additional
program f205181b and trace 520e2e86 passed 10 positive cases and held 21
invalid requests without partial payment or effects.

The 20-foot sphere stays fixed when upcast. The 4d10 Piercing roll grows
by 1d10 per level above fifth. Initial saves share damage, each creature
saves independently, success halves rounded down, and later exposures
respect the same per-creature per-turn limit. Difficult Terrain affects
movement. Sight-based Wisdom (Perception) checks against a subject in
the area take disadvantage. Observer membership alone, hearing and
attacks do not. Existing advantage cancels the disadvantage. Loss of
concentration and expiry retire the contributions and future saves.

One assembler consumes the terms on their owners. The previous flat
merge confused damage base slot with radius growth. The other path
required a wall even for a sphere. Both have been removed. Stable
subscription keys derive from the consequence and timing. The existing
save/grant and travel ports still support their own input contracts.
The host supplies observations of range, membership and perception.

## Frozen transfer

The [only input change](transfer.json) moves existing fields onto their
own supported Rule under the same spell. Eleven move continuous terms.
Zone of Truth moves its boundary. The new owners inherit the original
source and context. The reader has to consume each owner, keep all
prior evidence and edges, and reproduce exact program bytes. In the
[paired transfer](transfer-plan.json) Fog Cloud kept radius growth,
Blade Barrier kept fixed damage with cover and terrain, Sleet Storm
kept a cylinder with its saves and both walls kept distinct occurrences.
The [receipt](receipt.json) lists all twelve. All 164 prior cases and
31 new requests matched under both ordinary and opaque root identities.
221 graph mutations were refused. Substituting another probe hash failed
preflight. No inference, paid calls or live actions.

The first transfer attempt 7a3c9369d7d1927d99c18130 stopped on proof
comparison. Loaded edges were JSON arrays and in-memory edges were
tuples. We normalized the representation, retained every edge check,
registered a new pair and ran both arms again. Control Gold, compiled
rows and report matched the first pair byte for byte. Both arms use
compiler a44429c5, Rust dfa0f789, binary a7134ba6 and runner ce2225af.
The transfer differs only in the graph treatment and control reference.

| Arm | Receipts for seeds 17 and 71 | Seconds | Peak KiB | Gold | Report |
|---|---|---|---|---|---|
| Control | d7d71e946d38fdd25a254049 / c9fb748f430e6b569da49a63 | 7.83 / 7.62 | 512608 | 33342d0f | fdef5b79 |
| Transfer | 7d95edea49b92b26f033152a / af0d45e7fb9b7e234b2b0ce2 | 7.65 / 8.05 | 513864 | 91631888 | 755d4ccc |

**Coverage gained one spell.** 78 complete, two partial and 259 held
across 339. Of 79 program records, one is restricted Sunburst.
Hideous Laughter still lacks binding. The twelve transfers demonstrate
independence of ownership on already executable spells. They add zero
to coverage. Unrelated behavior is protected here by byte parity.
Moving sources, separate lifetimes per section, multiple casts and
automatic spatial decisions remain outside the comparison. Reuse this
owner test before proposing further area readers. A new shape, movement
rule or clock still needs its own evidence and execution test.

## Reproduce privately

Use the [earlier environment](../occurrences/README.md) with its retained
Y/transfer17 report, Gold, compiled rows and reference binary. Export
OM, RE, BB, T, P, Z, X, Y, DUNGEON_RESEARCH_ROOT and a new private
directory Q. Use RulesIngestion compiler 9684c83 with this study,
RulesEngine 44be392 and the matching DungeonOverMind preflight records.
Keep the actual binary and source pins. A different build requires a
new registration. Run the build in RulesEngine, the rest in RulesIngestion.

    CARGO_TARGET_DIR="$Q/target" cargo build --locked --offline --features controls --bin composition-probe

    K=evals.semantic_lifting.srd_effects.composition.area_composition
    for stage in control transfer
    do
        python -m "$K.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$K.study" "$stage" "$Q/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$Q/${stage}17$ext" "$Q/${stage}71$ext"
        done
    done

Only aggregate results and fixtures belong in the repository. Gold,
source text, compiled rows and detailed observations stay private.

## Refresh the shared catalog

[Current instructions and 259-hold findings](transfer/README.md#refresh-the-shared-catalog).
The command below is historical at b215c96.

Use the [single catalog](../../catalog.csv) for spells, abilities and
actions. Filter kind spell for the 339-root denominator. The current
status, reader, stop, program and trace columns come from the verified
baseline plus measured deltas. The 260 old treatments, including Insect
Plague, stay attached to their original rows. Their assertion, area and
alias stops describe historical comparisons. Only the Insect Plague row
changed in this refresh. All 1,411 non-spell identities are unchanged.

Keep the [earlier paired reports](../occurrences/transfer/README.md) in
X, Y and J. Use the current transfer Gold for evidence. The renderer
checks both private control and transfer pairs against fixed digests.
Run from the RulesIngestion root after the paired replay.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    python -m "$M.catalog" "$Y/transfer17.gold" "$X/trial17" "$X/trial71" "$Y/transfer17" "$Y/transfer71" "$J/trial17" "$J/trial71" "$J/alias17" "$J/alias71" "$Q/control17" "$Q/control71" "$Q/transfer17" "$Q/transfer71" "$Q/transfer17.gold" | cmp - evals/semantic_lifting/srd_effects/catalog.csv
