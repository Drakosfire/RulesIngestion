# H4 · Casting and persistent area results

**75 complete, two partial, 262 held in the offline contract.** The
[339-row catalog](../../spell_coverage/results/areas.csv) counts a spell
once. All 65 earlier behaviors matched. Sunburst and Hideous Laughter
retain their partial boundaries. There are 76 emitted programs because
Sunburst already had a restricted program.

## The timing diagnosis

The old generic reader routed every header except a plain Action to
reaction eligibility. Among the 81 previous trigger stops, Gold supplied
45 extended entries (including some with a ritual option), 16 Action
or Ritual choices, 13 ordinary Bonus Actions and four Bonus Actions tied
to a hit. All 78 now yield timing terms. Shield and Counterspell still
need evidence-backed interrupt bindings. Plant Growth needs an explicit
choice between casting alternatives.

Across 339 roots, 332 produced a timing component. Four additional roots
outside those 81 lacked usable source bindings in this reader. See the
timing_stop column. Only Silence completed among the 81. The other 77
with timing terms now stop at effect binding. That stop is deliberately
conservative. The reader does not yet attempt every combination of those
entries and effects. Of the previous 90 unknown consequences, nine
completed and 81 still stop there.

The engine checks a supplied own-turn action opportunity separately from
the funded slot. Test the preceding hit's actor, subject, kind, revision,
turn and immediacy. Reaction eligibility uses the existing window.
Long casts require continuous caster turns with Magic actions and focus.
A missed action or lost focus interrupts the attempt without spending.
Rituals require preparation in this contract, add ten minutes and spend
no slot. For Silence the effect clock starts at completion. At six
seconds per round a ritual started at zero completes at 100 and expires
at 200. No effect is emitted while in progress. The 20 additional
timing cases exercise decisions independently of complete spells.

## What transferred

[Four controls](examples.json) and [six additional cases](additional.json)
use the same common program and Rust batch. The supplied host facts
describe positions, membership, dice faces, action availability, timing
and events. Save success, payment and consequences come from the engine.

| Spell | Settled / refused | Deciding behavior |
| --- | ---: | --- |
| Grease | 3 / 10 | Standing at appearance, each entry or own turn end. Falling outlasts the source. Standing spends movement. |
| Black Tentacles | 4 / 10 | Independent saves with one limit per creature per turn. Damage allocation, restraint through exit, escape and release. |
| Fog Cloud | 2 / 8 | Radius by slot, affected lines of sight, attack opposition, dispersal and focus. |
| Silence | 2 / 10 | Normal and ritual casts. Full containment for Deafened and Thunder immunity, sound and verbal restrictions. |
| Entangle | 2 / 7 | Exclude the caster on appearance. No save on later entry. Escape belongs to one recipient. |
| Sleet Storm | 3 / 7 | First entry per turn and start inside. Prone, lost focus, exposed flame and difficult terrain. |
| Blade Barrier | 2 / 7 | Wall dimensions, strongest cover, limited saves, round down before resistance. |
| Stinking Cloud | 2 / 6 | Poison immunity, start save, Action and Bonus Action restriction through turn end, wind. |
| Spike Growth | 3 / 7 | Search or prior visibility. Damage per distance increment including split moves. |
| Zone of Truth | 2 / 6 | First entry and turn start. Caster learns result. Failure restricts deliberate lies only inside. |

In total 25 settled, 78 refused and two interrupted or still casting.
The 105 area cases and the 20 timing cases each replayed with renamed
spell identities. All 121 single-field deletion and extra-field variants
were rejected. The legacy suite rechecked the original 55 and all ten
contribution traces, including the 202 pinned worker tests.

## How much generalization did we demonstrate?

**Six of six selected spell identities transferred after the freeze.**
The compiler, Rust sources, binary, tests used for scoring and prior
controls remained pinned. The comparison added [owner-backed Gold
facts](held-fields.json) and independent case expectations. It starts
from the same full Gold and reapplies the four development amendments.
For example, Entangle already recorded a Strength save and an escape
check. Its owner gained explicit initial-only timing, caster exclusion,
escape cost, DC source and duration. A list of required owner fields
guards against accidental omission. It is manually reviewed.

The six examples and their needs were known when designing the vocabulary.
Wall limits, cover, hazard detection, travel increments, truth constraints
and end-of-turn action suppression were anticipated before the freeze.
The four controls alone did not exercise all those capabilities. This
tests reuse without further consumer edits. It cannot estimate coverage
for unfamiliar spells. These are manual Gold extensions. Replaying
unmodified source data alone was outside this test.

## Decisions and boundaries

* Keep event ID, ordered turn and elapsed combat round distinct. A
  creature may enter twice before a new turn. Some effects charge both
  entries and others allow only one save. Leaving can remove a local
  restriction without removing the failed-save history.
* The host supplies a complete observation stream for one source. A
  missing event cannot be reconstructed. Geometry, hearing paths,
  visibility, forced travel, speech intent, unrelated modifiers, focus
  changes and action availability are adjudicated inputs. Movement
  inside starts with an explicit distance segment, including the
  portion of a crossing inside the area. The tested policy carries
  incomplete increments by creature and counts forced movement.
* The tested truth constraint persists after a later successful save
  while its application depends on membership. An independent posture
  survives area release. A turn-limited impairment can persist after
  departure. These choices are explicit in the fixtures.
* The engine proposes effects on a private snapshot. No persistent
  encounter writes, general spatial resolver, concurrent area scheduler,
  automatic inference or H5 admission. Other sources' cover, terrain
  and defense facts come from the host. A general reaction interrupt
  queue and complete host recovery for long casts remain open.
* The 262 holds have multiple obligations. Prioritize by complete clauses
  and the number of genuinely new primitives. Advancing past an entry
  check alone produced very little whole-spell coverage.

## Evidence

[Setup and development freeze](README.md) · [Transfer registration](https://github.com/Drakosfire/DungeonOverMind/blob/8e4b2b3a/Research/preflight/catalog.json)
· [Frozen harness](https://github.com/Drakosfire/RulesIngestion/tree/542e82a/evals/semantic_lifting/srd_effects/composition/areas)
· [RulesEngine](https://github.com/Drakosfire/RulesEngine/tree/d547fa2/src/lifecycle/subscriptions/life/composition)

Use the proof17 baseline from the development replay and fresh filenames.

    python -m $ZM.study transfer
    PYTHONHASHSEED=17 python -m $ZM.study transfer "$Z/a"
    PYTHONHASHSEED=71 python -m $ZM.study transfer "$Z/b"
    cmp "$Z/a.gold" "$Z/b.gold" && cmp "$Z/a.compiled" "$Z/b.compiled"
    python -m $ZM.catalog "$Z/a" "$Z/b" | cmp - evals/semantic_lifting/srd_effects/spell_coverage/results/areas.csv

Seeds 17, 71 and 91 yielded byte-identical reports, Gold and compiled
programs. Local receipts c568e62aea910a2b485d1e15, 8c8f448c2a299e57931f7799,
ba4f580ffad4732717704e17. The third whole offline replay took 10.61 s
with peak RSS 553864 KiB. This includes compilation and regression tests.
No model calls.

| Artifact | SHA-256 |
| --- | --- |
| Gold | 308915b5db581858a087481e5b823442a88c8dc6aed914adb2c8f6178c3248bd |
| Compiled | fa53f53d0f228d9261d79e641c7f2a6e6db9614f85ce8c6c9dc86e35ee17ea89 |
| Report | 31dabd43dd69eaa3291fe5d50c0403890098f1001179121845c54eb589fc4b16 |
| Catalog | f6e765d2e9dce7f104843a704397570c62bfddd859262c7df2dfc2bde82d6438 |
