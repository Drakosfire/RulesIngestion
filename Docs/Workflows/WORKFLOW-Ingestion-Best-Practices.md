# Docling source preparation

Before changing converter versions or enabling heading analysis, follow the [Docling decision and replacement test](../Design/DECISION-Docling.md). The [SRD replay](../Research/Docling-SRD/README.md) shows how heading depth affects the packet adapter.

Use native Docling serialization for new rules-graph packets. Store the book, Docling JSON and run artifacts under the project’s corpus directory. Keep the structured export for page provenance and geometry.

For the SRD, use the flat verified JSON for packet preparation. Check native section levels before supplying a different export. When levels differ from the flat control, hold the changed projection for verification. The adapter and review builder match literal `## ` headings. Keep inferred levels in a separate file keyed by export digest and item reference. Never overwrite the saved export or flatten an unfamiliar book to force it through this adapter.

**Goal 4B hold.** Keep the flat packet input and default six-level diagnostic control. Do not propagate any candidate ancestry to packets, graph assertions or retrieval. The [qualification report](../Research/Docling-SRD/GOAL-4B.md) records a no-go for Goal 5. Call the review method with verified publisher parent IDs where available. Preserve both alternatives and the common local suffix, and check boundary conflicts separately. The full path requires independent review even when all available ranks agree.

Inspect structure separately using [native section references](https://github.com/Drakosfire/RulesIngestion/blob/582e7cbc1c8a63ac36a6edcb310fd11365c5ab4c/Docs/Workflows/WORKFLOW-Docling-Sections.md). Preserve the verified export and both level maps. Enable picture traversal. Compare bookmarks plus style against style alone with numbering disabled in both. Review changed parents and section ends, repeated titles, fields and column conflicts. Check independent source regions even where both paths agree. Treat all ancestry as provisional. Look up physical spans on each item and carry printed labels only where verified. The [Goal 4 audit](../Research/Docling-SRD/GOAL-4.md) describes the reproduction steps and known errors.

1. Reuse verified Docling JSON for the same PDF and edition. For a new PDF, save Docling's structured JSON using its JSON export.
2. Run the [packet preparation command](../../README.md#ingestion-prepare-source-packets). Add `--pages 45 91 161 162` for a targeted replay. Page numbers are one-based physical PDF pages.
3. Review `packets.json` and `citations.json`. Verify source fields, owner boundaries, table headers and continuations before sending packets to extraction. Pass `packets.json` to the Buddy mechanics pilot with `--physical-citations physical-citations.json`. Retain the manifests on the host. Keep gold outside model inputs.
4. Validate graph outputs separately for contradictory claims, missing operands and invalid citations.

`physical-citations.json` binds the serialized packet bytes and contains any review bundles with proven source context. These can cite a printed heading or table, both halves of a physical continuation, or the antecedent to a local rule clause. They surface source evidence for review and do not approve execution. The adapter still writes `packets.json` and `citations.json` for existing consumers. When selecting a subset, include physical origin pages for copied headings and the source pages needed by the rule backgrounds you want to inspect. A missing neighboring page cannot produce a cross-page bundle.

The adapter uses picture traversal to preserve text nested under Docling images and native HTML to retain table spans. It assigns cross-page fragments to their physical pages and carries supported source headings. Some continuations still need both page packets to reconstruct a complete rule. Some tables arrive as flattened prose and need source review. Record these findings at the affected page rather than encoding ruleset-specific repairs.

The 12-page SRD rerun recovered 286/336 clauses versus 256/336 for Mark III. The remaining Silence contradiction first appeared in model-generated graph text. Adopting the source renderer and approving whole-book graph extraction are separate decisions. See the [checkpoint history](../Learnings/SRD-Checkpoint/README.md).

The [archived Mark III workflow](archive/WORKFLOW-Mark-III.md) and its executables are for reproducing historical reports. Existing Stage B consumers retain their archived artifacts. The Docling command produces Buddy packets and a citation map.
