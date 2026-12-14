# Goal 4C · Embedded records and returning to the enclosing section

**2026-12-13 · Hold Goal 5.** A single logical tree represents the tested embedded records. A single parent per unsplit Docling item cannot represent every printed passage. Keep the source and packet controls unchanged. [Goal 4B](GOAL-4B.md) · [Paired scores](hierarchy-4c.csv) · [Decision](../../Design/DECISION-Docling.md)

## What changed

On physical p. 108 Animate Objects (text 2782) opens at H7. On p. 109 Animated Object (2790) ranks H4 because its title is larger. Global ordering closes the spell. Next, Actions (2802) ranks H8 and Antilife Shell (2804) ranks H7. Both remain under the H4 record, contaminating later spells through p. 112 and beyond. Picture 0 covers 2790–2798 only. Immunities, Senses, CR, Actions and the action text are body siblings outside that picture.

The experiment borrowed a spare level between the host and its children. This preserved the record through 2803 and closed both the record and its enclosing spell immediately before 2804. Local promotion to H8 alone lost the record at Actions. All six independent checks on p. 109 passed with the intermediate level, versus five for local and one for global. All five distinct ends passed versus four and three. This page was disclosed and scored separately.

## Tools and scope

- [Docling heading inference](https://docling-project.github.io/docling/usage/heading_levels/) combines bookmarks, numbering and typography. Inspection of the installed 2.158.0 heading model confirmed document-wide style ranks. Saved 4B inputs use numbering off and the higher ceiling. [Hierarchical chunking](https://docling-project.github.io/docling/concepts/chunking/) consumes existing structure. The picture hierarchy alone ends early.
- [PyMuPDF4LLM IdentifyHeaders and TocHeaders](https://pymupdf.readthedocs.io/en/latest/pymupdf4llm/api.html) reuse size frequency or outlines. Neither supplies a missing return boundary here. Reused PyMuPDF style matches and checked drawing rectangles for sidebars. No new layout model, document conversion or chunker. This was a capability comparison, not a measured alternative conversion.
- Keep the two 4B views and native reference order. Learn recurring styles of first children of pictures (at least two occurrences). For an unbookmarked title outranking its preceding unbookmarked host, require the next heading at host rank or higher to resume the host style before any bookmark. Exclude host styles also found inside pictures. The broad version found 13 entries but reduced 93/93 development paths to 68/93 and 20/20 ends to 16/20 by nesting peer records under internal sections. Reject it.
- Four entries survived. Compare moving the title one rank below the host (local) with inserting an intermediate rank (scope). The final arm also coalesces consecutive same-page, same-title bookmarked headings when the second is deeper, ignoring intervening non-heading wrappers. This can hide genuine repetitions. No title strings, page numbers, reviewer labels or reference IDs select an entry. No fallback for unrecognized structures.

## Frozen audit

Three independent reviewers saw only the PDF and instructions after all four predictions were frozen. Six anchors per physical page, 78 unique source matches with no manual joins. The 72 scored anchors cover pp. 22, 38, 47, 54, 96, 110, 131, 136, 166, 179, 223 and 260. Fresh judgments on an exposed book. Pages intentionally stress these mechanisms. No inference of representative whole-book accuracy. Use the [4B scoring definitions](GOAL-4B.md), including exact normalized title chains, local suffix of up to two, all-witness prefix agreement and first outside heading per distinct leaf path.

| Fresh panel | Immediate /72 | Local /72 | Full /72 | Prefixes /100 | Ends /71 |
|---|---:|---:|---:|---:|---:|
| Goal 1 raw all-level-one index |69|0|0|0|54|
| Goal 4B global |69|48|38|66|58|
| Local |69|59|54|79|60|
| Scope |69|64|62|90|63|
| Scope plus repeated titles |69|65|63|90|63|
| Minimum passing counts |71|71|69|95|68|

The CSV calls the last arm duplicate. All 25 full gains and zero losses came from 24 anchors on four spell pages plus one on p. 260. These are correlated wins. All nine remaining incorrect paths were silently inferred. Ambiguous outer attachments and differing reviewer treatment of bold run-ins remain in the first score. The zero-silent-error gate fails independently.

| PDF page | Failure and next evidence |
|---|---|
| 22 (4 paths) | Text 459 joins Neutral on p. 21 to the unrelated sidebar on p. 22. Its two provenance spans [0,104) and [105,290) survive. The sidebar title 461 is furniture. The real continuation is 462. A formula became a heading and two run-in roles are missing. |
| 47 (1 path) | Table 72 precedes its governing Fighter Class Features heading in native order. A last-heading stack cannot recover this relation. Two end disagreements involve the same ordering. |
| 54 (1 path) | Sidebar placement is debatable. The interruption is real. Inspection beyond the scored anchors found texts 1291–1292 on p. 55 still under Breaking Your Oath instead of resuming Channel Divinity. |
| 260 (3 paths) | Two Assassin titles without matching bookmark evidence survive as separate ancestors. Duplicated titles are not necessarily wrong owners. |

The original 99 checks retained 98 immediate, 98 local, 93/93 labeled full paths, 20/20 ends and 286/288 publisher proxy edges. On the disclosed 4B panel, 50/72 full became 59/72 without losses. Six inherited spell errors on p. 112 and three duplicate-title errors on p. 259 cleared. The other 13 were six grid rows under the previous entry (95), two displaced sidebar/table paths (24), one displaced class table (36), two caption-role disagreements (46, 178), one title inside table cells (185) and one record title labeled text (222). The p. 46 Polar Land boundary also remains missing as a separate heading. Preserve the two disputed 4B boundaries without rescoring.

## Cost and demolition

Same host, single-thread numerical settings, saved ranks, five paired index builds and all-reference inspections per arm. Median elapsed milliseconds and process peak MiB were global 185/355, local 182/353, scope 185/355 and final 187/355. The earlier 4B observation was 209 ms. Goal 1 native load/traversal/fingerprinting was 1.802 s and 319 MiB, adapter 224.465 s and 372 MiB. Different work. New times exclude loading, typography extraction, ranking and serialization. No paid calls.

The comparison helper adds 34 lines to the experimental 185-line 4B index module. The reduced experiment removed the second document walk and superseded adjacency check, iterating the existing index instead. Both views matched all 14,943 paths and 2,922 ends each, with identical review decisions (142 ms median, 318 MiB in a separate process with different bookkeeping). Retain only research receipts. No changes to the production adapter, dependencies or the diagnostic interface. Identical native serialization preserved all 14,836 spans. Verified original PDF, export, source manifest and all three Goal 1 packet/citation hashes. This checks identity, not output correctness.

## Next experiment

Use existing provenance spans to represent interruptions and resumptions without rewriting the native tree. First test whether a cross-page item can expose two logical parents on disjoint spans and reconnect its actual continuation. Then test displaced table attachment independently. Keep spatial containment, logical ancestry and printed references separate. Test false splits on genuine continuations. Require another frozen independent audit before adoption.

Local receipts under Projects/.codex/rules-cite-edge-admission/scratch/goal4c include protocol.md, frozen.sha256, review.sha256, SHA256SUMS, freeze.log, scored.log, simple.log and the four prediction files. Candidate SHA-256 a2f4fc745f02d1a0d36a6ab6a8258f8257dbe9c63af92823063449f8fc48d957. Source passages and reviewer inventories stay local.
