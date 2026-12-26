# H4 · Mechanical closure at the derived AC baseline

**Decision.** Try a direct stabilization action before designing another
large family. Spare the Dying has an owned effect with condition, HP,
not-dead and range-by-level fields. RulesEngine already tracks stability.
The missing connection is an action that sets stability without simulating
a death save. First try the unchanged action factory on a source-backed
temporary graph. Require a living zero-HP recipient, scaling range,
cleared counters, no HP award and renewed risk on damage. Reject a dead
or positive-HP recipient. If the factory cannot express the transition,
save that failure before extending the interface. Do not count an unlock
until the full cast and subsequent life transitions replay.

## Evidence and limits

[292 decisions](results/closure.csv) · [339 statuses](results/current.csv) ·
[graph inventory](results/spells.csv) · [rule signals](results/signals.csv) ·
[source unit IDs](results/sources.csv) · [four actual graph interventions](../gold_only/README.md)

This is a contract and saved-evidence review. RulesIngestion 6ee7365,
RulesEngine c11d0fa, DungeonOverMind c44774e5 AC overlay. The two saved
AC artifacts agreed byte for byte. Rebuilding current and mechanics with
the hash-checked inputs reproduced both tables. The base remains 46
constructed, one partial (Hideous Laughter), 292 held. These are offline
identities, independent of live admission. No inference, new experiment,
Gold edit, Rust replay or production change. Do not infer a graph-only
ceiling. Only four held spells received paired graph edits in the earlier
study. All four advanced to attack growth and still had extra behavior.
The ten old route failures include irrelevant probes and precede the AC
release. Never select a cause by taking their first nonempty value.

Each row has one principal obligation chosen by review, referenced to
the original SRD pages. Shared obligations are grouped explicitly by ID
in [obligations.psv](obligations.psv). The categories identify where to
investigate first. They are neither minimum change sets nor observed
compiler failure counts. Composition means recognizable behavior exists
on both sides of a missing connection. It may still require new Rust.
Capability means a distinct state, event, choice or operation appears
needed beyond the inspected contracts. World means the example turns
on information or changes outside the combat snapshot. Unresolved means
the representation or product boundary needs clarification first.

| Review | Roots | Graph review flags | Judgment flags | One planning tag |
|---|---:|---:|---:|---:|
| Composition | 41 | 12 | 1 | 5 |
| Capability | 180 | 43 | 31 | 14 |
| World | 67 | 17 | 42 | 34 |
| Unresolved | 4 | 0 | 0 | 2 |
| Total | 292 | 72 | 74 | 55 |

**Graph evidence is independent.** In the original inventory 275 roots
or their owned rules have mechanics fields. The 72 flagged identities
include 17 without such fields, 26 with anchor-only references on at
least one node, 23 with mixed references, 19 with concept/review
disagreements and one incomplete header (Water Walk). These overlap.
Protection from Energy has a resistance concept but no mechanics fields
in that inventory. A missing field need not be missing knowledge.
Inspect concepts, owners and source units before proposing an edge.
The old field-name heuristic missed at least one signal on 225 roots.
We exclude this noisy signal from graph flags. Inventory columns reflect
the original audit, not a reconstruction of every subsequent overlay.
Judgment text is inherited from the original review. Only 74 were flagged
there and none of those flags alone establishes mandatory GM intervention.

## Compare the actual contracts

Paths below are relative to RulesIngestion semantic_lifting and
RulesEngine src. The surface column selects a comparison, not a runtime
route. The closed dispatch in action_factory.rs (quote and funding) is
a separate boundary from internal operations.

| Surface | Reusable evidence and boundary |
|---|---|
| life | death.py follows damage and turn checks. lifecycle/subscriptions/life.rs tracks stable and counters. Death Ward intercepts a transition before it commits. |
| damage | attacks.py and damage.py have distinct attack and save paths. Ice Knife needs a save even on a miss. reaction.py and bin/reaction_probe.rs establish eligibility for Hellish Rebuke, leaving event attribution, reaction payment and return damage open. |
| condition | recipient.py requires concentration, incapacitation, zero speed and automatic failures. Blindness/Deafness has choices and retry fields. action_factory/condition.rs instead quotes a self cone ending next caster turn. Neither covers that choice or sustained Greater Invisibility. |
| ac | derived_ac.py and action_factory/derived.rs add and floor. Shield must reopen a hit. A recorded base cannot express Mage Armor's equipment predicate. |
| roll | roll_grants.py requires a d4 for attacks and saves together. Guidance selects a skill. Reusing the die would silently change its scope. |
| mitigation | mitigation.py and damage/allocation.rs consume defenses. Granting a chosen defense and forwarding actual damage to another actor require separate wiring. |
| healing | restoration.py and action_factory/restoration.rs cap recovery per recipient. Mass Heal needs a shared budget plus condition removal. |
| speed | elapsed_speed.py changes speed by a delta. A climb speed derived from current walking speed or a new flight mode changes the state model. |
| sense | sense_grants.py and action_factory/sight.rs use bounded timed touch. See Invisibility is self-only. Detect Magic also requires a query over the scene. |
| zone | multitarget.py operates over supplied targets. Persistent occupancy needs events and per-target history. Geometry can stay external. |
| actor | action_factory.py binds a supplied actor. Creating, commanding and replacing actors require lifecycle ownership outside that binding. |
| world | The factory has no general scene mutation or narrative knowledge interface. Keep these obligations visible without expanding Combat by default. |

**Next comparisons.** Of 41 composition leads, 28 have neither a graph
review flag nor a prior judgment flag. Even that subset is unproven.
The five single-tag leads are Spare the Dying, Ice Knife, Hellish Rebuke,
Death Ward and Greater Invisibility. Ice Knife is a useful independent
test of sequencing. Its attack and upcast links warrant review first.
Do not use a single tag as a cost estimate. The unresolved four are
See Invisibility, Identify, Nondetection and Dispel Magic.

## Reproduce and refresh

From RulesIngestion run the following checks. The join reads only pinned
tables. It rejects duplicate or missing IDs, unknown review classes and
inventory drift. Keep evidence and opinions separate on refresh. Inspect
the original graph again when an overlay changes a held root. Revisit
the affected obligation and contract, pin the new inputs, then regenerate.

    python -m scripts.closure_catalog | cmp - evals/semantic_lifting/srd_effects/spell_coverage/results/closure.csv
    python -m pytest -q tests/semantic_lifting/test_{hold,closure}_catalog.py

Source and attribution follow the [original audit](README.md).
