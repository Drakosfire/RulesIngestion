# What the 339 spells require · December 22, 2026

**Next proof recommended within H4.** Start with Inflict Wounds. Transfer to Circle of Death without changing the evaluator. Both ask for a Constitution save and half damage on success. They encode dice differently and differ in targeting. One is touch, the other an area. Supply already selected recipients and roll results. Require a common typed amount, slot increment, damage type, success divisor and rounding rule, with per-target results and exactly one shared roll where required. Reject incomplete bindings and double application. Require a successful save on odd damage, failed save, upcast and multiple recipients. Hold resistance and immunity unless explicitly supplied or qualified. Do not infer save-for-half from the family. Use Acid Splash as a save-for-none counterexample with character scaling. Retain Thunderwave for push and world effects.

## Read the evidence

Start in [spells.csv](results/spells.csv). Filter by spell, level, codes, judgment, first hold or lifecycle. Follow the spell ID to [required operations and signals](results/signals.csv) and [node, PDF page and source locators](results/sources.csv). The latter includes general and cross-reference pages. Each signal covers a root and its directly owned rules, so inspect the cited nodes for role and scope. [Method and frozen inputs](README.md) explain the classification contract and reproduction.

- **Observed compiler boundary.** 339 identities across levels 0–9, 797 unique direct rules. Both preparation routes stopped at the initial event on 318 roots and at evidence support on 18. These are first holds in a save-oriented compiler. A utility spell may need a completely different entry event. Do not insert placeholder saves.
- **Observed initial decisions.** Sleep, Hideous Laughter and Thunderwave compiled. Thunderwave stopped at voluntary policy in the lifecycle compiler. Sleep and Hideous Laughter matched the two real Rust lifecycle controls. See the prior [Rust replay](../README.md#rust-lifecycle-qualification). This audit compared program digests, without rerunning Rust or testing every possible cast. The bounded profile still assumes caller-qualified events, one maintained cast, chosen grants and supplied outcomes. No entire spell was newly qualified.
- **Representation.** Across 1,407 requirements, 435 had both a matching key and a concept signal, 256 keys alone, 283 concepts alone and 433 neither. The last group spans 250 spells. This is a search aid, never a semantic pass rate. Poison Spray needs review beyond its sparse fields. Darkvision has range on its rule but the role of range must be distinguished from touch delivery. A value match does not prove a sense grant.
- **Evidence compatibility.** 1,766 joined references and 102 PDF anchors. The first construction refused to treat Animal Friendship’s damage-ending clause as joined. We retained both reference kinds separately. 37 nodes have only anchors and 42 mix kinds. Across 42 spells at least one direct node has anchors. The compiler requires every reference on a node it reads to be joined. This explains the 18 early root holds and exposes additional downstream risk. A verified archive locator is not a verified quote. Do not drop anchors to make a program pass.
- **Header and join exceptions.** Water Walk alone lacks root duration and components. The header breaks across pages 173–174. Direct PDF inspection confirms one hour and V, S, M on page 174. Preserve both pages on repair. Concept links alone miss Befuddlement’s save and include Bless, Haste and Beacon of Hope as potential save requests even though they modify rolls. Attack links miss 11 marked attacks and include 8 other uses. Nine leveled scaling requirements lack the higher-slot link. Concentration links agree with all 133 marked headers. Filter join_checks for the exact differences.
- **Normalization.** Inflict Wounds uses base_dice, die_sides and extra_dice_per_slot. Circle of Death uses base_d8 and extra_d8_per_slot. Thunderwave uses base_slot_level and extra_dice_per_slot_level. Fireball uses base_d6. A spell can have save or save_ability inside mechanics without the typed trigger, recipient and role edges required by derive. Reconcile equivalent shapes in reviewed graph semantics. Reject conflicting values. Do not branch on spell identity in Rust.

## What would additional capabilities buy?

[Sequence and individual cohorts](results/sequence.csv) has one row per family. [All 300 pairs](results/overlaps.csv) shows intersections. These are authored planning estimates conditional on the shared assumptions in the method. The table starts from zero *general* families. The two bounded lifecycle proofs do not constitute universal coverage. Some previously demonstrated behavior reappears when its dependencies are counted.

| Families added in this scenario | Additional candidates | Cumulative | Cumulative excluding any anchor |
|---|---:|---:|---:|
| Saves, conditions, triggers, maintenance, scaling | 8 | 8 | 6 |
| Damage | 13 | 21 | 19 |
| Attack | 6 | 27 | 25 |
| Healing and health pools | 7 | 34 | 32 |
| Modifiers | 30 | 64 | 60 |
| Cleanse, permission and ability checks | 23 | 87 | 82 |
| Movement, zones and senses | 71 | 158 | 146 |
| Remaining families | 107 | 265 | 235 |

Damage touches 111 spells, including 72 with saves, 72 with scaling and 22 with attacks. These intersect. It unlocks zero alone. Seven spells have exactly the save, damage and scaling labels. Even there, Flame Strike splits types, Chain Lightning changes recipients, Hellish Rebuke is reactive and Sacred Flame changes cover. Keep these as later controls. Healing plus scaling isolates Cure Wounds, Healing Word and their two mass variants.

The order changes attribution. Move modifiers immediately after the first five and the count goes from 8 to 28. Damage then adds 16 to reach 44. In the opposite order damage adds 13 and modifiers 23 to reach the same 44. Modifiers combine very different operations, including advantage, resistance and AC changes. They have high reach but are a poor single implementation unit. Prefer the narrower damage proof, then reuse the amount and scaling work on healing. Separate checks from saves and qualify individual modifier rules before tackling spatial subscriptions. These are recommendations within existing work, not a new backlog.

74 rows have explicit adjudication flags. Supplying all judgments raises the final scenario from 265 to 339 by construction. Illusion credibility, a divination answer or the scope of Wish remain table inputs. The absence of a flag is provisional. No scenario is an execution forecast.

## Verification and limits

Offline comparison against the [registered plan](plan.json). The first strict unit-only construction stopped before measurement. Exploratory receipt c20b75b9879c1394882409d6 exposed classification gaps and 8e51a889576a11293599e204 checked the revised ledger. The final pair e09b22ecbc629a8c70f92d88 and 95708b3dade5ff82b688d6b5 reproduced all five files byte for byte with compiler digest f3d140a7fcf2d981c1c74c3b9b75a1279959108913312683ca73d408e6a5bd99. Verify locally with [checksums](SHA256SUMS) from a fresh output directory. 127 semantic lifting tests passed.

Only inventory, joins, compiler probes, hashes and set arithmetic were mechanically checked. The manual labels are neither independently adjudicated nor complete executable specifications. Review the original passages for every promoted capability. No new model calls, source rewrites, Rust changes, Buddy runtime changes or deployment.
