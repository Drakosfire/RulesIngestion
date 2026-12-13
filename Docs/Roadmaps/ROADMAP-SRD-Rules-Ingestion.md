# SRD source verification roadmap

**2026-12-13 · Paused.** See the [cross-repository roadmap proposal](https://github.com/Drakosfire/DungeonOverMind/blob/c581dd86889a77324ff332e30324a9833625fe25/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md) for sequencing and acceptance criteria. This page owns source work in RulesIngestion. It replaces the December 2 checkpoint sequence. Execution is a separate qualification. The generated graph remains unqualified for authoritative retrieval.

## Next proposed work

1. Reuse the verified 364-page Docling export. Pin source version, PDF and export digests and adapter revision. Distinguish physical and printed pages. Begin offline without OCR or model calls.
2. Enumerate headings, prose, nested picture content, table headers, spans, notes, formulas and repeated fields independently of model output. Check sampled regions against the PDF, including pages without alerts. Track omissions in the export separately.
3. Build logical regions across columns and pages. Retain each fragment on its physical page. Attach a governing witness for every inherited heading, owner or table context. Hold ambiguous links for review.
4. Test detection before repair. Remove a profile while retaining its actions, detach a note, swap adjacent owners and drop a continuation. Require precise findings and verify intact controls. Freeze before independent confirmation.
5. Reconcile the ledger to the export and hand Buddy the source, bindings, unresolved spans and review queue. Report coverage by layout, first loss, missed alerts, false alarms and reviewer minutes. Decide separately whether to scale an isolated diagnostic.

Each ledger entry should identify region and field, original spans, representation or exclusion reason, unresolved context and first failing stage. Separate raw results from repairs. An alert earns no recall credit. Keep gold and reviewer notes outside runtime inputs. Avoid per-book and per-question recovery logic.

The [Docling workflow](../Workflows/WORKFLOW-Ingestion-Best-Practices.md) describes today's adapter. Physical review bundles support inspection but cannot prove completeness. Mark III remains retired. The [Buddy guide](https://github.com/Drakosfire/DungeonMindBuddy/blob/main/Docs/Guides/GUIDE-corpus-ingestion-and-rules-pilot.md) owns runner settings. Terra is the latest comparison baseline. Provider defaults and permissions remain unchanged.

## Historical evidence

- [Superseded checkpoint sequence](https://github.com/Drakosfire/RulesIngestion/blob/ad7a35cf8dbc8af7c98f016190aef590d2fa965f/Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md)
- [Earlier transfer findings](../Learnings/LEARNINGS-Starting-a-new-ruleset.md)

The [checkpoint decision and evidence](../Learnings/SRD-Checkpoint/README.md) record the source audit, replay checks, validator, checkpoint receipts and full-book estimate.

The [three-Flash comparison](../Learnings/SRD-Three-Flash/README.md) follows the adopted source renderer and records model, schedule, cache and correctness evidence for the next go/no-go.

The [GLM cache-layout decision](../Learnings/SRD-Cache-and-Tables/cache.md) retains the existing request layout. The [dedicated table pass qualification](../Learnings/SRD-Cache-and-Tables/tables.md) records the separate source-table and downstream graph evidence.
