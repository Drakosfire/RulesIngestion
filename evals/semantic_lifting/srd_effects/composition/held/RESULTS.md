# H4 · 282 held spells after common execution

**No new complete spell under the tested changes.** Of 339 identities,
55 retain complete offline behavior, Sunburst and Hideous Laughter remain
partial, and 282 remain held. [Catalog](../../spell_coverage/results/transfer.csv)
· [Protocol and reproduction](README.md)
· [Follow-up design](https://github.com/Drakosfire/DungeonOverMind/blob/1c7bb4c6/Research/preflight/srd-held-check.md).

## What was actually measured

All 282 received owner-scoped changes in two reopened revisions. The compiler
saw the whole graph with no allowlist. In the original graph none of these
roots had a qualified owner or attack-effect role for the [shared
reader](../../../../../semantic_lifting/common_terms.py). In both treatments
258 reached compose and 24 reached action_links. Neither emitted even a
new partial program. No new cast reached Rust. The unchanged engine
replayed the protected 55, including 109 expected refusals in the offline
comparison. Each seed ran 202 Buddy worker tests. Omitting the relationships
for Blindness/Deafness, Phantasmal Killer and Vampiric Touch lost exactly
those three programs. Restoring them reproduced their complete proofs.
Renaming all 339 roots and labels preserved the programs in both arms.

The entry arm included 90 mechanical fields, the full arm 354, in addition
to roles and source joins. Seven first refusals changed between arms.
The 282 proposals cover a necessary relationship per spell and retain the
earlier detailed edits for 31. They do not exhaust possible graph rewrites.
A rejected role is evidence about this representation. A first refusal
does not establish the absence of the underlying mechanic. There are still
49 unresolved source references counted across 29 spell records.

## What worked independently

| Frozen consumer | Baseline | Treatment | Evidence |
|---|---:|---:|---|
| Finite duration in rounds | 192 | 200 | Dancing Lights, Message, Heat Metal, Moonbeam, Water Walk, Charm Monster, Planar Binding and Demiplane gained clocks |
| Maximum targets by slot | 2 | 11 | Jump and Spider Climb retained. All admitted vectors tested through level nine and rejected below base, level ten and boolean slots |

Five target-count gains reproduce the earlier Animal Friendship, Charm Person,
Heroism, Charm Monster and Freedom of Movement result against the common
baseline. **Four extend it** to Enhance Ability, Fly, Gaseous Form and
Banishment. A clock does not schedule a turn, and a count does not choose
a legal creature. These are component gains only.

## First refusal is sensitive to the rest of the graph

In the full arm, 84 first stopped at unknown consequence, 75 at trigger
terms, 31 at incomplete ownership and 27 at range. For instance Blur
needs self application with incoming disadvantage and two perception
exceptions. Giving it all of Invisible's benefits would be incorrect.
Protection from Energy and Stoneskin both yield 600 rounds but neither
publishes a revocable resistance. Hypnotic Pattern has separate effect
and ending owners, which collide at role selection before its dependent
conditions can execute.

[compose.lower](../../../../../semantic_lifting/compose.py) compares
has_rule owners with all incoming uses_concept references from nodes
carrying semantics. Shield mentions Magic Missile. Clairvoyance mentions
See Invisibility. Neither owns the other spell. With unrelated held
annotations withheld in three nonreferencing groups, **30 of 31** moved
past this check. Eleven then stopped at unknown consequence, six at
trigger terms, five at range, four at nonfinite duration, two at owner
role ambiguity, one at source support and one at grant binding.
Darkness still encounters the existing Sunburst reference. No reference
was deleted. The three groups produced exactly the same protected programs.

Further graph edits changed all six selected damage refusals. Weird
reached a missing condition_label on glossary_frightened after rounding
was qualified. A label alone cannot provide source-relative fear or its
different 10d10 and 5d10 pools. Harm and Finger of Death still had
unconsumed or missing relationships. Mind Spike stopped at slot growth,
Starry Wisp at an unconsumed attack and Sorcerous Burst at an ambiguous
inline attack. Their exceptional riders must survive any future change.

**Next H4 design question.** Can explicit ownership be checked independently
of cross-references while still rejecting a real second owner? Use the 31
as regression fixtures, with Shield and Magic Missile as a minimal pair and
Darkness as the existing-reference control. Require invariant decisions
when an unrelated spell is enriched. This is a reliability fix with no
forecast of immediate whole-spell gains. Keep effect production and
withdrawal separate from consuming existing defenses.

## Evidence trail

Use the immutable [original comparison](https://github.com/Drakosfire/DungeonOverMind/blob/07cea6c5/Research/preflight/srd-held.md),
plan.json and check.json for full input hashes. Local evidence stays private.
The first attempt stopped on a PDF locator in the standalone duration
probe. Record missing headers explicitly there. The second stopped on
a shared locator. Joining by owner and span fixed it. Water Walk and
Water Breathing share the same header prefix on the same page. The
preceding title in the verified archive resolves the correct unit.
No compiler or source-text fallback was added.

| Comparison | Seeds 17 and 71 |
|---|---|
| Original report | 053087433f00a023bdf75b09a9155e7dcaca6226d1deaae46f8b79f3256a5eb2 |
| Entry Gold | 5503cdc674dc6c09a3be13b186f295837a698fd0197d0ad56e4e5309469252b3 |
| Full Gold | 7e7a31625cbb9eb3eb4a978e1ac93fbb6d46c87e3cdb60e1288578929c22b23a |
| Paired report | d144560e1aba767b8cf43ced929e883de35e37a395ff664803f7b890a41a768c |
| Behavioral replay | e20b5c4e824a67b6f0a508e888439db9cb06a04a880e61c5cebe833b48bf4698 |
| Additional diagnostic | 80a5d460c347d6083223b4135924368df32cab6ad9fb980b039c152fe1b1688e |

Construction receipts were 104df01ec31fd69b2345075a and
064ec738b8c482c6331306d3, followed by 424a36e09ea41219a37a4c9c and
5235c1a2ceba1c5d35895849. Zero inference calls and zero model cost.
No production admission or deployment.

Regenerate the catalog only from the verified report pairs.

    python -m $MOD.catalog "$private/a" "$private/b" "$private/check-a" "$private/check-b"

The status, remaining clauses and prior program and trace hashes come
from common.csv. Earlier review and surface are historical planning labels.
Scope and fact identify a tested proposal. Stop columns are observed
reader diagnostics. Empty follow-up cells mean untested in that probe.
Clock integers are rounds. Capacity lists start at the spell's base slot.
Blank treatment cells identify protected controls.
