# H4 · Frozen area transfer

[Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-held259.md) · [Parent](../README.md) · [Single catalog](../../../catalog.csv)

The [treatments](graph.py) operate on private copies of Gold 91631888.
An inventory of each owner's native fields requests the area reader.
It does not convert the original recipient or assert applicability.
The six detailed reconstructions are independent of this forced route.
Use existing Web and wall [facts](../../occurrences/transfer/bindings.json).
For Moonbeam the area locator points to physical page 151. The parent
spell cites unit 555a629c on page 150 containing the cylinder, light
and movement. Test that unit on the area owner in the diagnostic copy.

For both clouds preserve direction, movement timing, source crossing,
entry, end, heavy obscuration, strong wind, limit and damage. Fold
Cloudkill's growth into its damage rule with the original growth
evidence. Check the duplicate range before keeping one header value.
Incendiary Cloud has fixed dice and a choice of direction.

Then omit the movement instruction and keep the source crossing.
Finally omit the crossing too. Only the latter stationary fragments
are candidates for the [Rust diagnostics](cases.json). Each has its
own oracle for slot growth, duration, save ability, damage type,
halving, timing and termination. These omissions cannot promote a spell.

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[Current results and refresh](../../clouds/README.md#refresh-the-shared-catalog). This study records the historical comparison at 952e8ad.

## Decision

**No new complete spell in the tested graphs.** Keep 78 complete, two
partial and 259 held across 339. The 79 program records include restricted
Sunburst. Hideous Laughter remains partial. Both clouds execute with a
fixed origin after two omissions. Neither fragment is a playable spell.

The [registered experiment](plan.json) reused the earlier 260 assertions
and their restored decisions, excluding only Insect Plague. The current
339-root baseline agreed on all 259. We compiled four variants and one
[follow-up](motion-plan.json) from reopened graphs with the frozen
compiler a44429c5, RulesEngine dfa0f789, probe a7134ba6 and bundle
4bb75bc0. Each also ran with opaque spell names and identities.

* **Inventory, 95ba20a3.** All 259 reached the area reader. Zero closed.
  The most frequent first stops were origin (88), area duration (61)
  and area roles (47). These are compatibility observations on a forced
  route. They do not establish the best implementation for every spell.
  A selection sphere alone does not imply continuing occupancy. Calm
  Emotions, Confusion, Delayed Blast Fireball, Freezing Sphere and Weird
  illustrate the distinction outside the 61 previously area-tested holds.
* **Six whole treatments, 49647471.** Incendiary Cloud and Cloudkill
  both read a 20-foot sphere, heavy obscuration and strong wind dispersal
  independently. The assembler stopped at the movement role. The old wall
  requirement is gone. The cloud damage clauses include an event for the
  sphere moving over a creature that fails the schedule reader.
* **Ordinary role control, e81dde89.** The new movement role itself
  could cause a refusal. We regenerated 49647471 exactly and changed
  only the two movement owners to ordinary area recipients. Both now
  stop on unconsumed direction, event and feet. Incendiary Cloud also
  retains the direction choice. The other four decisions match.
* **Crossing only, f754628d.** Remove the instruction to move the cloud
  and its marker. Both retain the crossing event and stop at event
  binding. This survives removal of the unsupported role.
* **Stationary diagnostic, a1ab8e03.** Omit only the crossing from
  that last variant. Both fragments now execute. Each settles seven
  requests and refuses eleven without partial effects. A shared roll
  supports separate saves with half rounded down. Re-entry and ending
  that turn cannot spend the same save twice. The next turn resets
  the limit. The 20-foot radius survives upcasting. Incendiary Cloud
  keeps 10d8 Fire and a Dexterity save. Cloudkill scales from 5d8 Poison
  to 6d8 and uses Constitution. Sight, wind, concentration loss, expiry,
  stale revisions and invalid rolls are covered. The proposed crossing
  input is refused. Actor movement requires membership.

The difference is observable at the table. A creature can remain still
while a cloud sweeps over it. The current [occupancy cursor](https://github.com/Drakosfire/RulesEngine/blob/44be392/src/lifecycle/subscriptions/life/composition/occupancy.rs)
uses move for travel inside the area. Replaying a fabricated actor entry
would discard the direction and timing rule and conflate the two events.
The smallest shared follow-up to investigate is a source turn instruction
plus observed crossings. Preserve the same per-creature, per-turn save
allowance across appearance, crossing, actor entry and turn end. A host
can report the swept occupants without computing geometry in H4. The
results establish the gap in these representations only. They do not
guarantee that adding one event completes either spell.

### Other boundaries

* Web now reads both Difficult Terrain and the sight-based check penalty.
  The cube still fails geometry. Anchoring, depth, collapse, local burning
  and exit or escape from restraint remain required.
* Moonbeam reads a cylinder of radius 5 and height 40 feet after the
  citation change. The boundary still contains unused terms. Keep Dim
  Light, later Magic actions, crossings and shape reversal through exit.
* Wind Wall and Wall of Ice stop at unrecognized roles. Isolated shape
  reads also refuse their geometry. Preserve Wind Wall's continuous
  grounded path and passage and projectile exceptions. Ice needs sections,
  displacement, destruction, breaches and separate growth for the pools.

Only the six detailed variants attempted full area reconstruction. The
other 253 received the native-field test, alongside earlier catalog
evidence. No claim of exhaustive impossibility follows from these trials.

## Audit trail

All 79 prior programs and proofs matched in every variant. Unrelated
refusals matched. The whole and stationary arms each replayed the same
195 earlier timing and area cases, including Insect Plague and both
walls, and rejected 221 graph mutations. The two main reports matched
byte for byte, as did the follow-ups. Substituting the compiler, engine,
binary, policy bundle, baseline Gold or graph editor pin failed both
gates. No model calls, paid services or encounter changes.

| Trial | Receipts for seeds 17 and 71 | Seconds | Peak KiB | Report SHA-256 |
|---|---|---|---|---|
| Main | a28e7a3125e4578157dfdd6e / e52e9c809ceaf26a752f7322 | 30.22 / 30.66 | 582384 | 4f2ba82226d89b03279cd18aaebb2f7fd6d3b68eeec792f976b3b029dd12c7ef |
| Ordinary area roles | defc02187ef8b87c29188bf1 / 2932fb91206e18c25f4ff1c5 | 7.56 / 7.63 | 511920 | 0dcba7d88b51bbdca1888ad0a7b796d8ad9498e9f2cc6a8a1db124e8df9692d2 |

Use the [parent private environment](../README.md#reproduce-privately),
including both Q/transfer outputs, original binary, and the earlier
J/trial17. Keep the registered inputs and export U as an empty private
output directory. From RulesIngestion run

    G=evals.semantic_lifting.srd_effects.composition.area_composition.transfer
    python -m "$G.study"
    for seed in 17 71
    do
        PYTHONHASHSEED=$seed python -m "$G.study" "$U/trial$seed"
    done
    cmp "$U/trial17" "$U/trial71"
    python -m "$G.motion"
    for seed in 17 71
    do
        PYTHONHASHSEED=$seed python -m "$G.motion" "$U/motion$seed"
    done
    cmp "$U/motion17" "$U/motion71"

## Refresh the shared catalog

Use the [current renderer](../../clouds/README.md#refresh-the-shared-catalog).
The command below is historical at 952e8ad. In the [single catalog](../../../catalog.csv)
filter by nonempty area_inventory_stop. Compare these six fields
in order. A blank means that treatment did not apply.

* **area_inventory_stop** records the forced native area route on all 259.
* **area_reconstruction_stop** records the detailed whole attempt on six.
* **area_components** lists isolated shape decisions and continuous terms.
* **motion_fields_stop** records the ordinary role follow-up on two clouds.
* **crossing_stop** retains the crossing after removing movement instructions.
* **stationary_replay** describes isolated requests after both omissions.
  Their hashes never enter the complete program or trace columns.

Keep X, Y, J and Q from [the previous refresh](../README.md) and the
two paired U reports above. Run from the repository root.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    python -m "$M.catalog" "$Y/transfer17.gold" "$X/trial17" "$X/trial71" "$Y/transfer17" "$Y/transfer71" "$J/trial17" "$J/trial71" "$J/alias17" "$J/alias71" "$Q/control17" "$Q/control71" "$Q/transfer17" "$Q/transfer71" "$Q/transfer17.gold" "$U/trial17" "$U/trial71" "$U/motion17" "$U/motion71" | cmp - evals/semantic_lifting/srd_effects/catalog.csv
