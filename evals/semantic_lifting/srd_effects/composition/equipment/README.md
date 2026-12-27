# H4 · Actor equipment

[Single catalog](../../catalog.csv) · [Registration](https://github.com/Drakosfire/DungeonOverMind/blob/a155e783/Research/preflight/srd-context-equipment.md) · [Prior grants](../direction/README.md) · [Execution contract](https://github.com/Drakosfire/RulesEngine/blob/347c01a/contracts/action-factory.md#actor-equipment-in-offline-h4)

**32 additional base attacks transferred through Gold alone.** Of those,
25 also settled the selected mastery. The remaining seven must stay partial.
These counts describe the offline action capability at the tested inputs.

| Compared population | Base hit | Mastery verified | Mastery held |
| --- | ---: | ---: | ---: |
| Development | 6 | 6 | 0 |
| Frozen additions | 32 | 25 | 7 |
| Total | 38 | 31 | 7 |

Both paired runs match byte for byte across result, compiled batch and
projected Gold. Each arm also compiles with opaque action identities,
requires identical outcomes and removes each source role individually.
The full prior comparison reproduces all 339 spell decisions (165 complete,
two partial, 172 held), both previous grants and their earlier traces.
The new programs for the two grants use actor equipment. Their program
hashes stay constant across table expansion. The older proofs retain
their own artifact hashes. No spell is promoted.

## What the comparison tests

1. Pin two local level-five PDFs by digest. They have text but no usable
   form fields. Use fixed-layout regions through Buddy's acceptance and
   replay contract in memory only. These synthetic fixture decisions
   confer no live authority. The reader retains page, line, version,
   class, scores, proficiency, printed bonus and damage. Treat selected
   training separately from a table's mastery label. Eight deliberate
   discrepancies fail binding. This tests one export layout.
2. Bind the fighter's four printed weapons and the rogue's dagger and
   shortsword first. Preserve both damaging unarmed options. Expand via
   the existing table schema for all 38. Nine weapons use actual printed
   lines. The other 29 use a synthetic proficient actor. For each weapon
   a separate hypothetical unlock checks its mastery. Neither equipment
   in a backpack nor a listed property is permission to attack with it.
3. The Attack owner supplies the available occurrences. Both immediate
   grants now delegate to that choice. Reuse the natural roll, turn
   damage, defense and life pipeline. Cover two-handed damage, second
   attack, blocked loading, costs on misses, distance, thrown stock,
   critical rider, immunity to duplicate spending and reaction limits.
   The reach adjustment is a reviewed sheet observation. The host supplies
   distances, hands, target size, clear movement and start/end clocks.
   The whip reaches 15 feet on its wielder's turn and 10 on either order.
   The actual actor cannot activate its printed Slow.
4. Cleave offers a distinct nearby target. Nick changes the Light cost.
   Push emits a checked displacement. Sap and Vex contribute to the next
   qualifying weapon roll. Slow supplies a capped speed reduction.
   Observe clocks on strike requests. There is no live clock integration.
   Topple needs an on-hit Constitution save and Prone consequence on failure
   for Battleaxe, Lance, Maul, Quarterstaff and Trident. Graze needs a
   modifier-based miss consequence for Glaive and Greatsword. Selecting
   either unsupported mastery returns an atomic hold.

A successful row attests the base and selected consequence exercised here.
It cannot certify every grip, combination, class feature or possible
follow-up. Attack stays partial because other choices include grapple
and shove. No general inventory changes, automatic species interpretation,
equipment UI, spatial solver or live Combat admission were attempted.

## Failed approaches and reproducibility

The pilot 18cbdc53f3abf34f42233bcc ran 41 cases. Expand the tests before
freeze to require a mastery attempt per row, critical damage and payment
refusals. The resulting control 208b3a23 passed both seeds. Transfer
a249b83efdfc8ce96bdd4589 stopped on trace comparison. Deriving stock from
every bindable row changed the old actor's returned ledger. Separate
observed inventory from selectable profiles. Keep stock fixed for the old
scenarios, preserving the entire original control digest. Register both
arms again with only that harness correction. Reader, compiler, binary
and engine fingerprints remained equal. Keep comparing full receipts.

| Arm | Seeds 17 and 71 | Seconds | Peak KiB | Settled / refused | Deleted roles |
| --- | --- | --- | --- | --- | --- |
| Control | e5423e2c7c98ba454354e375 / fb59adf92d0043c5f52e81f1 | 36.89 / 38.48 | 812756 / 813956 | 32 / 19 | 76 |
| Transfer | 686669abfe532fe1931c0a44 / 583f8c366b284d1c56bc2d4f | 40.19 / 39.84 | 812176 / 812360 | 111 / 79 | 108 |

Timings include rebuilding and replaying the baseline. No model calls.
Use the private direction environment and original paired inputs, compiler
ccc84fd, Buddy a2801d9f24a, RulesEngine 347c01a and gate a155e783.
Set BU, RI, RE and OM to their checkouts. Use D for the direction directory,
EQ for a fresh sibling output directory and PCS for the private PC source
root. Reuse the registered binary or register a different build. In
RulesEngine build with CARGO_TARGET_DIR="$D/target" cargo build --locked
--offline --features controls --bin composition-probe. In RulesIngestion run

    export PYTHONPATH="$RI:$BU/src:$BU/apps" DUNGEON_RESEARCH_ROOT="$OM"
    EM=evals.semantic_lifting.srd_effects.composition.equipment
    for stage in control transfer
    do
        python -m "$EM.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$EM.study" "$stage" "$EQ/$stage$seed"
        done
        for ext in '' .compiled .gold
        do
            cmp "$EQ/${stage}17$ext" "$EQ/${stage}71$ext"
        done
        cmp "$EQ/${stage}17" "evals/semantic_lifting/srd_effects/composition/equipment/$stage-receipt.json"
    done

Use the [catalog refresh](../linked/README.md#refresh-the-shared-catalog)
with equipment alongside direction. The public receipts contain derived
measurements only. Mechanical data adapted from the System Reference
Document 5.2.1 by Wizards of the Coast LLC, available at
[D&D Beyond](https://www.dndbeyond.com/srd), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
