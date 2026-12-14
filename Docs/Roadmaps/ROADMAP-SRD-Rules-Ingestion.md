# SRD source verification roadmap

**2026-12-13 · Goal 3 complete. Goal 4 is next.** Follow the [cross-project sequence and acceptance criteria](https://github.com/Drakosfire/DungeonOverMind/blob/80cd96a5b9caeb55ae290a92bf7bcc3c04f05c1b/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md). RulesIngestion owns source quality. Buddy owns retrieval. Execution and portability qualify separately.

## Settled decisions

Keep the verified 364-page export and unchanged adapter. Goal 1 established the native inventory and performance baseline. The Goal 2 overlay scored 82/99 against 83/99. Retire the overlay as a development base and retain its regression cases. The [Docling survey](https://github.com/Drakosfire/RulesIngestion/blob/ebea4ac84318c3ba28a7498936e59f225db5b3cf/Docs/Research/Docling-SRD/README.md) already compared versions and hierarchy signals. Use the [decision record](https://github.com/Drakosfire/RulesIngestion/blob/ebea4ac84318c3ba28a7498936e59f225db5b3cf/Docs/Design/DECISION-Docling.md) for any proposed replacement.

Reuse saved measurements, inventories and packets whenever applicable. Skip repeated benchmarks, conversion and model calls. Test only a decision still open, a changed boundary or an outstanding blind qualification.

## Goal 3 · Configuration selected

Keep flat JSON for packets with core 2.108.0 as the reproduction control. Use docling-slim 2.158.0 with core 2.109.0 and parse 7.28.0 for separate hierarchy analysis. Enable bookmarks and style, disable numbering and key results by export hash and item reference. Keep outline destinations, line geometry and typography available with the original PDF, native spans, boxes and page bindings.

The [11-page adapter check](https://github.com/Drakosfire/RulesIngestion/blob/ebea4ac84318c3ba28a7498936e59f225db5b3cf/Docs/Research/Docling-SRD/README.md#goal-3--adapter-boundary) preserved local text but lost all 37 review bundles and four available previous-page origins under deeper headings. Keep continuation logic until native witnesses cover those cases. [PR #35](https://github.com/Drakosfire/RulesIngestion/pull/35) removes redundant dictionary serialization. All 364 pages retained identical manifest bytes. Median manifest construction alone dropped from 0.5168 to 0.2044 s. The design index retires Mark III TOC guidance.

## Next source work

| Goal | Remaining question | Demolition opportunity |
|---|---|---|
| 4 · Hierarchy | Can native evidence separate fields from titles, link item tables and identify conflicts between order and parent paths without relying on Markdown? Preserve uncertainty and source witnesses. | Remove duplicate inference where upstream functionality covers it. |
| 5 · Projection | Can native traversal, cached context or on-demand rendering deliver equivalent packets faster? Compare to Goal 1. | Eliminate redundant rendering, copies and Markdown reparsing. |
| 6 · Ownership | Which governing subjects, continuations and table notes survive? Reuse reviewed controls and combine fresh blind hierarchy and ownership review. | Retire superseded carryover heuristics without losing protected bindings. |
| 7 · Completeness | Can we detect missing profiles, wrong joins, detached notes and dropped continuations? Reuse existing audits and inspect uncovered risks. | Remove duplicate checks while retaining independent omission detection. |

Check live callers before removing obsolete code, flags, dependencies and instructions. Use existing evidence for settled removals. Preserve source, gold, receipts and invariant tests. Mark III remains retired. Check historical Stage B consumers before removing executables.

## Handoff

Give Buddy source spans, bindings, unresolved regions, first-loss findings and review costs. Preserve physical and printed pages separately. Alerts earn no recall credit. Keep gold and review notes outside runtime inputs. No entirely untouched SRD rules pages remain. Keep unseen qualification open.

Goal 8 measures structured-source retrieval first. Goals 9–10 test selective interpretation and graph value only for demonstrated gaps. Goal 11 decides scoped adoption after blind review. The [Docling workflow](../Workflows/WORKFLOW-Ingestion-Best-Practices.md) and [Buddy guide](https://github.com/Drakosfire/DungeonMindBuddy/blob/main/Docs/Guides/GUIDE-corpus-ingestion-and-rules-pilot.md) retain operational ownership. This plan starts no run or removal.

## Historical evidence

- [Superseded checkpoint sequence](https://github.com/Drakosfire/RulesIngestion/blob/ad7a35cf8dbc8af7c98f016190aef590d2fa965f/Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md)
- [Earlier transfer findings](../Learnings/LEARNINGS-Starting-a-new-ruleset.md)

The [checkpoint decision and evidence](../Learnings/SRD-Checkpoint/README.md) record the source audit, replay checks, validator, checkpoint receipts and full-book estimate.

The [three-Flash comparison](../Learnings/SRD-Three-Flash/README.md) follows the adopted source renderer and records model, schedule, cache and correctness evidence for the next go/no-go.

The [GLM cache-layout decision](../Learnings/SRD-Cache-and-Tables/cache.md) retains the existing request layout. The [dedicated table pass qualification](../Learnings/SRD-Cache-and-Tables/tables.md) records the separate source-table and downstream graph evidence.
