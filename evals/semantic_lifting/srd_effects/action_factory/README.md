# H4 · action construction

**Goal.** Derive only the decisions still needed after a pinned action is
selected. Transfer across damage and lifecycle operators and both actor
representations. Do not infer a grant from a displayed name.

Use the [multi-target setup](../multitarget/README.md) with
[registration](https://github.com/Drakosfire/DungeonOverMind/pull/254).
Keep reviewed inputs and builds private. Export S as the prior research
scratch root. The Mira fixture reader imports the old module paths.

    export SEVEN="$S/sl7" EIGHT="$S/sl8"
    export SC="$B/apps/live_control_server/integrations/dungeonmind_statblocks/openapi/dungeonbuddy-statblocks-v1.json"
    python -m scripts.action_factory_build "$A" "$Z" --out "$OUT"

The compiler reuses revision 11, distribution, slot and lifetime rules.
The runner checks 13 omitted relationships across four routes, then
validates synthetic occurrences through Buddy Evidence and generated
SpellcastingMechanicOutput. Reviewed IDs and sources are supplied facts.
The additional opaque identity is a synthetic sibling of an existing
rule family. Its separate artifact is for construction tests only.

## What transferred

[Compiler](https://github.com/Drakosfire/RulesIngestion/pull/126) ·
[Rust controls](https://github.com/Drakosfire/RulesEngine/pull/15) ·
[Contract](https://github.com/Drakosfire/RulesEngine/blob/a378cbb/contracts/action-factory.md)

The previous batch required an already chosen spell, tier, targets,
damage faces and DC. The factory now constructs those decisions in order.
The engine has no spell or actor name branches. It still needs reviewed
identity, usage and eligible candidates. No new Gold Graph delta was
needed for the four controls.

| Occurrence | Decisions observed | Resolution observed |
|---|---|---|
| Acid Splash | No slot question. GM identifies area members. Approved scaling level 13 asks for 3d6. Level 1 asks for 1d6. | Shared 9 gave 0 on success and 9 on failure. |
| Circle of Death | Slots 6 and 7 offered. Choosing 7 asked for 10d8. | Shared 30 gave 15 and 30. |
| Inflict Wounds | One funded tier skipped the payment choice. A second target was rejected. | One failed save took 6 from 2d10. |
| Sleep from Mira | Prepared or Magic Initiate. Only the latter offered a free use and slot together. | The existing evaluator supplied the DC. One Wisdom save failed and granted Incapacitated. The exempt recipient owed no roll. |
| Sleep from a monster | The same target, replacement and Wisdom decisions followed a typed casting group. | The same lifecycle result. Cancellation produced no handoff. |
| Ephanna-shaped PHB occurrence | Cross-edition hold. | No substitution, grant or spend. |

The synthetic sibling duplicates an existing family under opaque action and
rule IDs. The compiler rebuilt the damage and batch parents and included
the extra action in a second catalog. The same binary constructed its area
and dice requests. It was absent from the original catalog. This proves
identity independence within a supported family, not arbitrary new rules.
Its final status is control_only. Review and new admission data still apply.

## Reproduce

Use Buddy 9aab4b698f3 and DungeonOverMind ad8cc5ce. Follow the environment
above and choose an unused private OUT directory. The gate verifies the
occurrences and Combat snapshots before passing them to the scorer.

    (cd "$RE" && cargo build --locked --offline --release --features controls --bins)
    python -m scripts.action_factory_build "$A" "$Z"
    python -m scripts.action_factory_build "$A" "$Z" --out "$OUT" --score

48 responses include intermediate questions, retries, terminal holds and
downstream calls. Eleven invalid replies or inputs were refused. These
are protocol checks, not a spell count. The earlier nine overlap and
five-target replays retained their response digests.

| Material | SHA-256 |
|---|---|
| Catalog | 92b76827da52e3e07c5347ea4fbe53ce5f15a02612e9c528ba4438c463143495 |
| Synthetic catalog | 4543e35e63938b03957de7e71cd65efc3a009c8366da12a23879a73f57bcb7b6 |
| Six actor inputs | 364d46cfcbc11c246eefe9a579557e0319d874888a733e492526242be9f95600 |
| Responses | e5e7e7845f678ad4b32a3b469121484d126d3b7372d07f5700730e2504a4a9ae |

## Keep these boundaries

* A monster slot group is evidence of capacity. It cannot establish
  remaining uses, authorization to upcast or character scaling. Require
  reviewed tier access and scaling. Ask only for unknown balances.
* A source revision and occurrence identify the entry. The harness
  supplies reviewed bindings, synthetic Buddy Evidence widgets and the
  archived level-one Mira profile. It does not extract grants from a PDF
  or qualify arbitrary player classes. The PHB example is derived from
  the staged card, not a live read of Ephanna.
* Area membership is GM-supplied. Geometry and casting legality stay
  outside this control. The damage adapter asks for one shared pool before
  dispatching the existing save requests. Lifecycle entry takes adjudicated
  totals and separate trait facts. Its event indices order an isolated
  history, not the live clock.
* The caller joins handoffs to the exact Combat facts. One stale answer
  cannot cross a revision. Authentication, atomic resource spending,
  concentration replacement, persistence, recovery and undo remain H5.
  A generic attack operator and a real modal have not been qualified.
