# Docling source preparation

Use native Docling serialization for new rules-graph packets. Store the book, Docling JSON and run artifacts under the project’s corpus directory. Keep the structured export for page provenance and geometry.

1. Reuse verified Docling JSON for the same PDF and edition. For a new PDF, save Docling's structured JSON using its JSON export.
2. Run the [packet preparation command](../../README.md#ingestion-prepare-source-packets). Add `--pages 45 91 161 162` for a targeted replay. Page numbers are one-based physical PDF pages.
3. Review `packets.json` and `citations.json`. Verify source fields, owner boundaries, table headers and continuations before sending packets to extraction. Pass `packets.json` to the current Buddy rules pilot and retain the citation map on the host. Keep gold outside model inputs.
4. Validate graph outputs separately for contradictory claims, missing operands and invalid citations.

The adapter uses picture traversal to preserve text nested under Docling images and native HTML to retain table spans. It assigns cross-page fragments to their physical pages and carries supported source headings. Some continuations still need both page packets to reconstruct a complete rule. Some tables arrive as flattened prose and need source review. Record these findings at the affected page rather than encoding ruleset-specific repairs.

The 12-page SRD rerun recovered 286/336 clauses versus 256/336 for Mark III. The remaining Silence contradiction first appeared in model-generated graph text. Adopting the source renderer and approving whole-book graph extraction are separate decisions. See the [checkpoint history](../Learnings/SRD-Checkpoint/README.md).

The [archived Mark III workflow](archive/WORKFLOW-Mark-III.md) and its executables are for reproducing historical reports. Existing Stage B consumers retain their archived artifacts. The Docling command produces Buddy packets and a citation map.
