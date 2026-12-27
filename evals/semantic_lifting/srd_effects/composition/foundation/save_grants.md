# H4 · Saving throws that grant ongoing conditions

Historical freeze. Use the original revisions for these commands. [Current common execution and replay](../common/README.md).

**Blindness/Deafness passed offline.** This follows the [35-candidate
audit](../remaining/review.md#blindnessdeafness). That historical comparison
still had zero complete transfers. Only this one of the 35 was retested.
The other ten candidates with a save-to-effect relationship remain unproven.

[Goal and ruling](https://github.com/Drakosfire/DungeonOverMind/blob/414e2e1e/Research/preflight/srd-save-grants.md)
· [Graph change](https://github.com/Drakosfire/DungeonOverMind/blob/414e2e1e/Docs/Plans/RulesGraph/srd-save-grants.json)
· [Compiler](../../../../../semantic_lifting/save_grant.py)
· [Evaluator](https://github.com/Drakosfire/RulesEngine/blob/f1abc77/src/lifecycle/subscriptions/life/composition/save_grant.rs)
· [Independent cases](../../../../../scripts/save_grant_cases.py)

## What changed

The original graph already owned the Constitution save, both choices,
visibility, recipient retry, one-minute duration and higher-slot growth.
The compiler previously tried to join those owners as ordered actions.
The upcast owner contributes only to capacity. One cast now pays once
and offers one through eight recipients at slots 2 through 9.

Follow the qualified choice edges to condition concepts and then to
definitions. The identifiers use different naming conventions. Matching
names or stripping a prefix would miss that difference. The shared graph
lacked the reviewed sight facts on the Color Spray path. Import only its
definition. Importing its timing would expire this spell on the wrong turn.
Deafened needed a forward definition link and an explicit empty set of
attack modifiers. Silence about modifiers cannot establish their absence.

**Ruling.** Bind a choice per selected recipient before rolling. The source
allows a caster choice and leaves coordination across upcast recipients
unspecified. The host supplies membership, visibility, distance, immunity,
the selected d20 face, modifier and ordered round/turn facts. The evaluator
compares against the original DC. It emits the condition, unavailable
sense, automatic failures for dependent checks and attack modes. It does
not roll dice, solve visibility or adjudicate substitute senses.

At level 3, one recipient lost sight and one lost hearing. At DC 15,
10 + 4 retained sight loss while 10 + 5 released hearing loss. The next
10 + 5 released the remaining recipient. Checks use current modifiers.
An independent cast survives. Expiry wins over a simultaneous retry.
Existing concentration survives casting and its loss cannot end this grant.
A separate synthetic Rust test exercises maintenance and no retry.

## Evidence

The compiler and oracle were fixed before comparing the two graphs. The
baseline rebuilt the exact Invisibility revision. The candidate added
reviewed bindings and sensory definitions together. This isolates the
graph bundle, without attributing the gain to any one field.

| Check | Result |
| --- | --- |
| Original six artifacts and proofs | Identical in both arms |
| Existing scenarios per arm | 42 + 21 passed |
| Candidate before bindings | Incomplete ownership |
| Candidate with bindings | 16 settlements, 19 rejected requests |
| Opaque spell, owners, concepts and definitions | Same case expectations |
| Missing, inconsistent or ambiguous graph dependencies | 18 rejected |
| Worker regression | 83 tests including both Holds and Color Spray |

The two zero-inference runs took about seven seconds each including graph
reconstruction and all checks. This measures offline qualification.
Receipts c99a4aa0aab79ee0b287b71e and 60816f7e5f1584162c064164
produced identical report SHA-256
af3c2957d3705d323237a9179866c2b9aece48e0f140a3988baf50364b666a50.
The candidate revision was
c7da5b47f229e69df96bbf0099f123b70fbc8409cef6630cf18d4e8fd09ee617.

## Reproduction

Use the local [foundation inputs](README.md), its first reopened snapshot,
check-17 reference and result-17 Invisibility report. Set DUNGEON_RESEARCH_ROOT
to OverMind at 03fdc35c or later with the same catalog entry. BB points
to the unchanged Buddy attack bundle. COMPOSE_BIN is the controls-only
composition-probe built at RulesEngine f1abc77. The [manifest](save_grants.json)
pins exact bytes including scripts. A different build needs a reviewed pin.
The preflight rejected a substituted reference before construction.

    python -m scripts.save_grant_transfer "$GRAPH" "$BASE" "$REFERENCE"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.save_grant_transfer "$GRAPH" "$BASE" "$REFERENCE" "$OUT/seed$seed"
    done
    cmp "$OUT/seed17" "$OUT/seed71"

## Boundary for Combat

Keep program, cast, recipient and condition identities together, persist
the original DC, and supply current modifiers at each turn end. The host
must deliver all boundaries in order. Offline replay detects duplicates
within the supplied stream but cannot reconstruct omitted turns. It assumes
one ordinary turn per actor per round. Independent source IDs are preserved,
without replaying their own mechanics. The supported definition vocabulary
covers these sensory effects. Other consequences, cross-cast interactions,
live persistence and the statblock chooser require separate verification.
No H5 admission, automatic extraction or change to the 339-spell catalog.
