# H4 · Reconcile existing capabilities

**[Open the single spell, action and ability catalog](../../catalog.csv)** ·
[Goal and gate](https://github.com/Drakosfire/DungeonOverMind/blob/2fd69541/Research/preflight/srd-reconcile.md) ·
[Capability owners](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/Reports/H4-capabilities.md)

[Current results](../equipment/README.md) · [Catalog refresh](../linked/README.md#refresh-the-shared-catalog). The following counts and commands describe the historical reconciliation at af94672.

## Decision

Keep **75 constructed, two partial and 262 held**. The 339-spell comparison
preserved the compiler and Rust evaluator. A new area binding reached the
area reader on 64 holds. None produced a program. More specific Gold
on six changed three first refusals. No new spell reached Rust.
This measures two concrete additive treatments. A source-preserving rewrite
or other relationships could produce a different result.

The previous review called all ten area successes capability gaps.
That label aged badly. A family tag cannot tell us whether the right
consumer can accept every consequence together. Review the relevant
consumer, its entry conditions and the remaining clause on each row.

## Read the catalog

* Use **id** across updates. Filter **kind** to spell for coverage. The
  maintained review columns are **gap_family**, **related_capability** and
  **remaining**. They record the principal open dependency and the nearest
  available behavior. They make no claim of an exhaustive rule specification
  or of a lower bound on engine work. For example, ability checks, attack
  modifiers and activation all exist. The contribution reader still requires
  plain Action casting. Foresight needs a long cast and a wider set of rolls.
* **basis** distinguishes 198 reviews using earlier probes, 58 new binding
  probes and six with further detail. All 262 had entry and full treatments
  before this study. 255 yield casting modes. Preserve source uncertainty
  separately, including 49 previously unresolved references across 29 holds.
  A missing timing component, role or citation can precede a deeper issue.
* **reader** and **stop** belong to the last whole-graph baseline.
  **area_binding** and **area_detail** show the new observed refusals.
  Blank means no observation in that column. **earlier_review**,
  **prior_obligation**, planning labels, clock, capacity, codes, judgments
  and entry/full stops are historical. **source_pages** follows the spell
  review. **pdf_pages** follows available physical source metadata.
  **source_refs** contains Gold evidence locators. Some are page anchors.
  **owner** on a held spell is its earlier tested owner.
* [Actor equipment](../equipment/README.md) adds 38 native weapon rows.
  Filter kind weapon. The program digest identifies each compiled profile.
  The trace identifies its base hit. Consult the paired transfer receipt
  for the separate selected mastery trace, including seven refusals.
  Attack is partial. Set equipment beside direction for refresh.
* [Immediate attack grants](../direction/README.md) add two qualified
  nonspell rows with separate owners and the same label. Filter reader
  `offers` for these proofs. Keep them outside spell coverage. The
  refresh needs the paired direction files beside context.
* The original inventory has 12 listed actions, six ability scores, 101 explicitly
  linked action options and 1,292 feature, trait or action evidence records.
  The latter include class level and invocation rules, species and creature
  references and mechanics with action fields. See [the selection rules](catalog.py).
  These are graph identities. Several can describe one ability. Display
  labels fall back to humanized IDs. Owner links here include association
  or list context, never runtime entitlement. Wisdom cites the ability list.
  Keep the remaining 1,410 original rows **unassessed** for standalone execution. Partial tests of
  individual features still stand. Untyped prose and embedded stat block
  lists without separate identities remain outside this inventory.
* Keep new evidence on this path. Edit reviews in catalog.csv, refresh measured
  fields from a reviewed run and compare the diff. Extend the renderer and
  tests in the same change for new evidence or admission. Keep old CSVs
  immutable as pinned research inputs. Link current decisions only here.
  The runtime consumes its signed-off release artifacts independently.

## What changed

The [previous replay](../areas/RESULTS.md) showed that ten selected areas
worked and left the other roots on earlier readers. The [frozen dispatch](../../../../../semantic_lifting/common_terms.py)
needs an explicit field inventory. Using the original Gold, declare it on
every hold whose owners all identify the area recipient (61) and three
sphere cases with delivery roles (Insect Plague, Cloudkill, Incendiary Cloud).
This includes deliberately weak controls such as instantaneous or world
effects. The area reader rejected 14 origins, 13 incomplete field sets,
11 missing mechanics, ten geometries, eight evidence bindings, four roles,
three durations and one owner shape. None of these counts estimates unlocks.

Six holds share the **same earlier obligation text** as a successful area.
Add [reviewed details](claims.json) on 16 existing owners. Leave earlier
keys, evidence, qualifiers and links intact. The area reader requires
disjoint keys across owners and exact roles. This is why separate phases
with the same dice keys can fail before the reader reaches any dice.

| Earlier example | Further observation | Residual behavior from source review |
|---|---|---|
| Entangle and Black Tentacles | Web moved from missing mechanics to role | A supported cube with light obscurement, flammable sections and their own clocks |
| Fog Cloud | Darkness still failed field completeness | Alternative object origin, opaque covering and level-limited dispel |
| Blade Barrier | Wall of Fire and Wall of Thorns reached the missing event check | Initial versus later damage changes by side, save or damage type. Thorns also changes movement cost |
| Blade Barrier | Wall of Ice still failed field completeness | Section HP, destruction and replacement by a second hazard |
| Blade Barrier | Insect Plague kept its delivery-role conflict | Light obscurement and scalable exposure damage alongside terrain |

**Design implication.** Keep timing, shape and consequence bound to the
specific occurrence that owns them. A flat field union loses the distinction
between damage on appearance and damage on a later crossing. First test
whether two phases with different save or damage policies can share one
source without duplicating payment, membership or expiry. A moving source
crossing an actor is a separate event question. Eight holds have moving
zones as the primary gap. No claim that one change would finish all eight.

## Reproduce and verify

For the historical command below use RulesIngestion af94672. SRD 5.2.1. Baseline RulesIngestion e28dec9 and RulesEngine d547fa2.
Use the [existing area environment](../areas/README.md) including OM,
RE, T, P, Z and BB. BB is Buddy's pinned attack_bundle. Point
DUNGEON_RESEARCH_ROOT to OM. Keep the private transfer17 report, Gold,
compiled output and Z/target/debug/composition-probe. From RulesIngestion
use fresh output names in a private directory X.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    python -m "$M.study"
    PYTHONHASHSEED=17 python -m "$M.study" "$X/a"
    PYTHONHASHSEED=71 python -m "$M.study" "$X/b"
    cmp "$X/a" "$X/b"
    python -m "$M.catalog" "$Z/transfer17.gold" "$X/a" "$X/b" | cmp - evals/semantic_lifting/srd_effects/catalog.csv
    python -m pytest -q tests/semantic_lifting/test_h4_catalog.py

Receipts 3f476decd7f923d42d9cc090 and 8a81c64eaa51ecd84cb556c3.
Both returned bbd408c9b93cb1ac2223a492152058fb15a5d9f9923971033c51c3f2e283249b.
[Plan and digests](plan.json) · [Runner](study.py). A substituted engine
digest failed preflight. Both treatments preserved 76 full output records
including restricted Sunburst. Hideous Laughter still lacks target binding.
Both compared opaque programs and the 64 opaque refusals. Each repeated
121 graph rejection controls, 105 area cases (25 settled, 78 refused,
two pending or interrupted) and 20 timing cases with Rust, including
identity changes. Earlier unchanged traces were reused by program equality.
No new inference, worker qualification, deployment or H5 admission.

Names and mechanical categorizations adapted from the System Reference
Document 5.2.1 by Wizards of the Coast LLC, available at
[D&D Beyond](https://www.dndbeyond.com/srd), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
