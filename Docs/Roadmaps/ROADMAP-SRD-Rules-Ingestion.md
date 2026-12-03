# SRD rules ingestion roadmap

**Updated 2026-12-02.** The 12-page checkpoint returned a **no-go**. The adopted source renderer and three-model comparison preserve the no-go. The next gate is verified proposal correctness and executable coverage. The objective is a whole-SRD graph with auditable citations and validated rules behavior. Use this roadmap for sequencing. Record experiment results in the owning learning notes and link them here when a milestone changes.

The [checkpoint decision and evidence](../Learnings/SRD-Checkpoint/README.md) record the source audit, replay checks, validator, checkpoint receipts and full-book estimate.

The [three-Flash comparison](../Learnings/SRD-Three-Flash/README.md) follows the adopted source renderer and records model, schedule, cache and correctness evidence for the next go/no-go.

The [GLM cache-layout decision](../Learnings/SRD-Cache-and-Tables/cache.md) retains the existing request layout. The [dedicated table pass qualification](../Learnings/SRD-Cache-and-Tables/tables.md) records the separate source-table and downstream graph evidence.

## Source renderer adopted

Native Docling is the [default source-preparation workflow](../Workflows/WORKFLOW-Ingestion-Best-Practices.md). Mark III is retired to historical reproduction. The source replacement is based on the matched 12-page comparison. Whole-book graph approval remains a separate milestone after source review and graph validation.

## Starting point

The verified Mark III replay is the source baseline. The existing SRD gold and 41 behavioral cases are evaluation inputs. On twelve SRD development pages the candidate recovered 470/491 clauses and preserved all 41 behavioral outputs. The blind PHB candidate recovered 49/54 versus 35/54 for control, but trailed 32–35 outside one dense table. The evidence supports reviewed batches and a staged whole-book diagnostic. See the [qualification findings](../Learnings/LEARNINGS-Starting-a-new-ruleset.md).

## Sequence and exit evidence

| Step | Work | Exit evidence |
|---|---|---|
| **1. Audited · Audit PDF-to-Mark III fidelity** | Trace the rendered PDF, saved Docling export, joined unit and model packet. Use the PHB Summon Construct DC and Awakened Mind patron as diagnostic fixtures. Add SRD fixtures for a recovered table, a valid join and adjacent owners that must remain separate. | Each fixture has a first-loss verdict and precise physical citation. Identify which failures warrant converter tuning and which belong to graph binding. |
| **2. Replay required · Repair and verify source loss** | Replay saved artifacts from the first failing stage. Recover missing fields with targeted visual evidence where needed. Verify headings, table headers and notes, reading order, owner carryover and page citations. | Reviewed fixtures recover the intended information without damaging verified joins, citations or owner boundaries. Record unresolved fields. |
| **3. Checkpoint validator exercised · Build the cheap validator** | Check every page and rule locally for missing source rows, broken citations, orphan owners, missing operands and conflicting claims. Compare against SRD gold and rerun the 41 behavioral cases. Generate a review queue with PDF crop, packet and claim, plus a ledger of first failure and ruling impact. | Known fixtures trigger the right findings. Preselect independent audit pages, including ordinary pages and random pages with no alerts. Freeze scoring and acceptance criteria before the run. |
| **4. Checkpoint complete, whole book held · Run a checkpoint batch, then the whole SRD** | Freeze the candidate, source manifest and model route. Run a representative first batch before expanding. Track elapsed time, cached and uncached input, output, retries and cost by pass. Persist packets and receipts for replay. | Review the checkpoint against source and gold. Pause on ruling-changing errors or recurring source loss. If it passes, finish under the same configuration and account for every page, including failures. |
| **5. Pending · Decide how to use the graph** | Compare the full output against gold. Independently inspect flagged and randomly sampled clean pages. Report first-pass coverage by page and clause, owner and operand errors, citations, state changes and cost. Keep repairs distinguishable from first-pass output. | Record separate decisions for citable retrieval and executable rules. Require regression preservation and source-backed rulings for executable admission. Quarantine unresolved claims and record where they limit coverage. |

Follow the [Buddy corpus-ingestion guide](https://github.com/Drakosfire/DungeonMindBuddy/blob/main/Docs/Guides/GUIDE-corpus-ingestion-and-rules-pilot.md) for current runner and accounting requirements. Use the [new-ruleset procedure](../Learnings/LEARNINGS-Starting-a-new-ruleset.md) when transfer to another book becomes a separate qualification.
