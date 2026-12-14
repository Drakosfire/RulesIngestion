# Why RulesIngestion starts with Docling

**Decision · 2026-12-14 · Retain the verified Docling export as the SRD control.** **Structural sufficiency tested. Goal 5 remains held.** No conversion upgrade, ownership change or whole-book graph approval follows from this decision.

The job is to give Buddy the right passage with its governing context and a verifiable citation. A beautifully rendered paragraph attributed to the wrong creature fails. A correct cell with its unit or exception missing fails too.

[Capability survey and 364-page experiment](../Research/Docling-SRD/README.md) · [Source workflow](../Workflows/WORKFLOW-Ingestion-Best-Practices.md) · [Cross-project roadmap](https://github.com/Drakosfire/DungeonOverMind/blob/c722b4eecd25345d8bf6a34bba2a8801bae57418/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md)

## Knowledge representation · Source adapter boundary

[2M evidence construction](DECISION-native-evidence.md) consumes the verified export before semantic extraction. Use the maintained native path for evidence. The prior packet adapter remains available for existing callers.

[Representation decision and aggregate results](../Research/Docling-SRD/REPRESENTATIONS.md) · 2026-12-14

Keep the Docling adapter independent of graph storage. Return a source revision, physical page, local span or cell address, printed text and available governing context. Keep ambiguous ownership and incomplete joins visible. A heading can suggest a subject. Only a supported assertion can establish the relationship.

For the next offline comparison, supply the same saved proposals to the existing graph reader and a view keyed by entity and assertion IDs. Keep source occurrences distinct even if labels coincide. Preserve the original packets and qualify individual claims, complete paths and consumer citations separately. Keep graph publication and whole-book expansion on hold.

## Binding and dependency decision · Keep the pilot bounded

[Cross-page study](../Research/Docling-SRD/BINDING.md) found 15/15 sampled assertions supported, five connected paths and only one complete outgoing set among 36 in independent graph review. Retain physical witnesses. Reject automatic section inheritance and deployment. The next bounded test should resolve typed clause targets before edge admission and selectively re-extract incomplete claims.

## Structural sufficiency decision · Keep the control

[Paired audit](../Research/Docling-SRD/SUFFICIENCY.md) found the same 34/253 links under current and independently reviewed structure on four additional pages. Revise 4H to bind citable continuations and owner headings. Revise 4I to test profile grids and governing notes selectively. Integrate 4J into graph qualification. Defer universal hierarchy resolution before bounded semantic experiments. Preserve adoption safeguards. Neither representation qualifies.

## Goal 4G decision · Reject automatic carryover

[Boundary audit](../Research/Docling-SRD/GOAL-4G.md) recovered all eight embedded starts in the reviewed subset. Nine captions counted as starts and one profile swallowed 12 subsequent fragments. Keep title witnesses for research and the existing packet control. Test scope closure before adoption.

## Goal 4F decision · Separate parent and subject

[Independent review and typed comparison](../Research/Docling-SRD/GOAL-4F.md) confirmed all six governing subjects were already ancestors. Derive the subject where evidence permits. Keep an override only for supported exceptions. Reject unconditional inheritance, universal materialization and production adoption. The hybrid found 67/80 subjects but silently assigned a Blood Hawk trait to Black Bear. Test a missing-title boundary detector before expanding scope.

## Goal 4E decision · Keep continuous indexing for research

[Window comparison and blind ledger](../Research/Docling-SRD/GOAL-4E.md) found identical recovery for two-page, three-page and continuous discovery. The continuous scan was fastest among those three. Retain native references and provenance ordinals. Reject window copies and automatic propagation. Test competing predecessors separately from governing scope.

## Goal 4D decision · Keep deterministic validation as the research baseline

[Cross-page audit and direct Terra comparison](../Research/Docling-SRD/GOAL-4D.md) found 61 genuine continuations, 17 distinct fields or paragraphs under the same entry and two unrelated intrusions among 80 native joins. Deterministic validation matched both model arms on the 52 blind pairs. False resumption, omitted candidates and displaced headings still preclude adoption. Next measure candidate coverage independently from adjudication. Preserve the saved export and Goal 4C controls.

## Goal 4C decision · Keep nested scopes experimental

[The frozen comparison](../Research/Docling-SRD/GOAL-4C.md) recovered all six Animated Object checks and improved fresh full paths from 38 to 63 of 72. Nine incorrect paths went unflagged. A single native item can combine unrelated passages. Test existing provenance spans and interrupted continuations before trusting item-level ancestry.

## Goal 4B decision · Reject automatic ancestry

The [frozen panel](../Research/Docling-SRD/GOAL-4B.md) gave the proposed corrections 50/72 complete paths versus 45/72 for the control. Six gains and one regression fail the preservation gate. All 22 errors escaped the disagreement check. Keep native ranks, publisher witnesses, typography, physical spans and the original packet control. Only the diagnostic interface changes. Observed, inferred, conflicting and unresolved relationships are distinct. No state authorizes propagation to consumers.

Do not adopt the peer, repetition, rank ceiling or inline-style changes. No change to the current serializer is justified. Reopen the decision only after testing discontinuous scope, captions, embedded records and shared errors on independent evidence. Do not advance to Goal 5.

## Goal 4 decision · Native references for inspection

Use [the read-only section index](https://github.com/Drakosfire/RulesIngestion/blob/582e7cbc1c8a63ac36a6edcb310fd11365c5ab4c/Docs/Workflows/WORKFLOW-Docling-Sections.md) over the verified document with picture traversal. Keep the Goal 3 bookmarks-plus-style levels as the primary suggestion and style alone as a conflict check. Keep numbering off. Retain both sets by snapshot digest. The document supplies physical parents, captions, cells and every provenance span. The index supplies candidate heading IDs and exclusive ends. Preserve explicit printed page labels separately and leave missing labels unknown.

[The development audit](../Research/Docling-SRD/GOAL-4.md) recovered 93/99 local paths but only 46/93 full paths. Style alone reached 69/93 through one cluster and lost 18 direct publisher links. Neither qualifies as an owner. Keep current packets. The measured paired reference pass took 0.838 s including input loading. [PR #37](https://github.com/Drakosfire/RulesIngestion/pull/37) removes repeated physical heading searches and duplicate terminology while preserving the control manifest. Goal 5 owns rendering costs. Goal 6 owns unsafe ancestry and independent review.

## Goal 3 decision · Keep packet and hierarchy inputs separate

**Packet control.** Reuse the verified flat SRD JSON and the Goal 1 serializer with docling-core 2.108.0, picture traversal and HTML tables for exact reproduction. Keep the workflow’s current CLI version distinct from the historical control. The adapter relies on level-one Markdown headings for scope and copied origins. Feeding the deeper hierarchy directly to it erased all 37 review bundles on the targeted pages. Keep the source unchanged.

**Hierarchy candidate.** For Goal 4 use the saved bookmarks-plus-style levels from docling-slim 2.158.0, docling-core 2.109.0 and docling-parse 7.28.0. Enable hierarchy, bookmarks and style. Disable numbering for this comparison. This avoids the observed subclass inversion. It does not resolve the paired table titles or field labels. Retain the flat control for packet creation and treat candidate levels as observations keyed to the same native items. Never derive a quote location from a candidate parent.

**Retain** the original PDF, native JSON, edition, both hashes, package versions, settings, physical and printed page mapping, ordered item references, text spans, boxes, grids, picture children and the original outline with destinations. Preserve parsed text-line geometry and font metadata or retain the ability to regenerate them from the PDF. Store level results by export digest, item reference, physical page and signal configuration. No full conversion is needed to regenerate these signals on this source.

**Demolition.** [PR #35](https://github.com/Drakosfire/RulesIngestion/pull/35) removes the redundant whole-document dictionary used by the review builder. The design index retires the Mark III TOC path from current guidance. Keep the old reproduction records and the current continuation checks until their replacements preserve citation evidence. The [targeted replay](../Research/Docling-SRD/README.md#goal-3--adapter-boundary) records the evidence and open questions.

## Why this choice

| Need | Evidence supporting Docling | Remaining risk |
|---|---|---|
| Revisit a claim without paying to extract a book again | One structured snapshot supports traversal, page views, HTML grids and offline experiments. We tested heading assignment against all 364 pages without rerunning layout. | Some signals live only in the PDF or transient parser state. Keep the original. |
| Audit where a fact came from | Item references, bounding boxes and multiple page locations let us distinguish a continuation from its earlier owner. | References are local to an export. Printed numbers and physical pages can disagree. |
| Preserve rule structure | The adapter carried 244 ordinary grids through HTML. Traversing pictures exposed 3,235 nested text items. | Six one-cell grids needed separate handling. A preserved grid can still disagree with print. |
| Minimize custom parsing | Layout, reading order, table recognition, OCR and optional heading analysis already exist upstream. Local processing permits replay without a hosted extraction service. | The source can contain role errors, ambiguous headings and incorrect order. Native features need qualification. |
| Keep iteration fast | Reading and traversing the saved book took 1.802 s on the test host. We can test projections against immutable evidence. | Producing the existing packets took 224.465 s. Measure our own serialization before blaming conversion. |

The earlier 12-page comparison recovered 286/336 claims with the thin adapter versus 256/336 through Mark III. Both used Docling. This supports the simpler projection and says nothing about which PDF converter would win. No competing converter has won or lost a matched trial here.

## Division of responsibility

1. **Docling** reads the PDF, recognizes regions, orders items and supplies text, grids, relationships and locations. Prefer an existing setting, serializer or parser API when it fits.
2. **RulesIngestion** retains the source and versioned native export, binds citations, exposes explicit uncertainty and verifies that consumer packets preserve the evidence. Keep inferred scope separate from observed text. Never move a quote to its owner's page.
3. **Buddy** retrieves and presents evidence. Evaluate citation correctness and complete support at that boundary. Evaluate deterministic execution separately.

Preserve the PDF hash, edition, native JSON hash, package and model revisions, options, run environment and page mapping. Archive compact outline and style evidence where needed. Keep derived levels in a sidecar keyed by export hash and item reference while testing. Markdown and HTML are views. Regenerate them from the saved evidence.

**Escalation order** — inspect the native object, check the projection, try an upstream option, then test a narrowly scoped supplement. Only compare full replacements for a measured gap that survives those steps. Keep new parsers, custom layout models and book-specific fixes out of the critical path.

## What would displace it

Apply the same burden of proof to a new version, a different PDF backend or a replacement converter, scoped to the stages changed.

1. **Freeze the comparison.** Use the identical source bytes, page ranges and page numbering. Pin dependencies, models, options, hardware, concurrency and scoring. For a converter comparison run both from PDF. For a serializer comparison give both the same saved export. Label cold conversion, warm replay and downstream retrieval separately.
2. **Prove evidence can be audited.** Require a reusable structured artifact with traceable text, page and region locators, order, nested content, headings, table cells and spans, captions and notes. Equivalent representations qualify. Map every scored quote back to print. Flag missing or uncertain evidence. Reject silent loss, invented text, wrong-page attribution or new wrong owners on protected cases.
3. **Prove usefulness.** Compare both the native output and the exact packets Buddy receives. Preserve known-good citations, joins, creature boundaries, rows and governing clauses. Report correct, wrong, missing and unresolved owners separately. Run frozen retrieval questions with ranking and downstream settings fixed. Count supported groups and fully supported questions. Keep Writer out.
4. **Challenge the apparent win.** Freeze both arms before independent reviewers inventory fresh PDF material without seeing outputs. Include dense columns, repeated titles, fields mistaken for headings, page breaks, tables with notes, pictures and ordinary prose. Report paired gains and losses by layout, including silent omissions and review minutes. Prior SRD cases are regression evidence. If untouched material is unavailable, leave blind qualification open.
5. **Price the result.** Repeat on the same host. Report wall time, throughput, page p50/p95, peak memory, storage, retries, human repair time and any service cost. Include adapter maintenance, model availability, licensing, data custody and migration effort. A faster conversion that needs more corrections may cost more overall.

**Switch** when the challenger passes the evidence and blind checks and reliably improves correct support, or ties quality and materially reduces end-to-end time or operating cost. Define material improvement and acceptable resource tradeoffs before running the trial. Correctness comes first, performance second. Keep the incumbent on a tie or inconclusive evidence. If only one layout benefits, qualify a bounded supplement with a measurable routing signal and compare its combined cost.

Record the decision here with the frozen inputs, per-case deltas, receipts and remaining limitations. Reopen on a reproducible source failure, upstream change affecting evidence, or a measured operational bottleneck. Prove the SRD use case before expanding scope. A second book is a later portability test.
