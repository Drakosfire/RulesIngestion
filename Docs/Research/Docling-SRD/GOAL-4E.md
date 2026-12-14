# Goal 4E · Do wider windows recover lost structure?

**2026-12-13 · Hold Goal 5.** Continuous indexing is the preferred experimental control. No architecture qualifies. The larger search found missing continuations, but it also introduced false links and displaced a previously correct return. Keep production packets and physical citations unchanged.

[Prior control](GOAL-4D.md) · [Failure ledger](ledger-4e.csv) · [Quality counts](quality-4e.csv) · [Timing and duplication](speed-4e.csv) · [Decision](../../Design/DECISION-Docling.md)

## Why the distinction matters

On pp. 64–65 a class table interrupts a sentence. All expanded arms found the real continuation across the table. They also linked the table itself to the resumed sentence and accepted the table heading as its owner. A larger window can expose both predecessors without selecting the right one.

On pp. 7–8 the frozen return mechanism correctly skips an inset. A competing route sees an uppercase restart and rejects it. Withholding conflicting results drops the valid continuation in all three expanded arms. The same conflict occurred in one continuous pass. Overlap alone did not create it.

## Method

SRD 5.2.1, all 364 physical pages, saved export SHA-256 cada40ad993b6abd7f4d14cfae7b041d8b064ceb101b165423248bbb2413af6f. Use docling-core 2.109.0 DoclingDocument.iterate_items with groups, pictures and all content layers. Page filtering selects items with any matching provenance. It does not isolate the correct substring. The document filter builds another document and remaps references. Use a single page-to-reference index and original provenance ordinals instead. No repeated Markdown serialization or reconstruction of reading order. Preserve the original character ranges and use the verified four offset corrections in a read-only view. Native traversal and 4C ancestry supplied the order and common context. PyMuPDF supplied the same PDF features as 4D.

- A exposes native multi-span pairs and their 4D outside returns. The previous 110 manually supplied opportunities are never input to discovery. All arms expose native role checks and the frozen 4C ancestry candidates for comparison. Only the last heading is accepted as immediate owner. This diagnostic also shows where an enclosing record is present but not the immediate heading.
- B and C process each consecutive two- or three-page interval in order. D processes the full ordered reference stream once. All use the same features and validator. A window can emit an owner only if both references are available. The underlying heading ranks already use book-wide evidence. This tests access to candidates, not independent re-extraction per window.
- Development added adjacency, then panel exit, then competing outer prose across a panel or table within 16 references. Adjacency recovered one additional development positive. The panel-only scan added no recovery and was removed. Competing prose recovered one more. Attempts to propose nearby headings and forward table relationships failed to increase positive recovery. Diagnostic variants B6/C6/D6 add panel titles, picture titles and inline predecessors one mechanism at a time. On development these moved discovery from 38 to 41 of 41 without improving 34 accepted positives. Exclude that complexity. No lexical rules, semantic model, graph, Writer or PDF reconversion.
- Freeze code, input digests and scoring before reading blind labels. Anchor matches use normalized text on physical pages. Split quotes bind at the tested edge. Repeated identical headings use the first occurrence. No predicted decisions were shown to reviewers.

Three independent PDF reviewers covered 12 development pages and 20 qualification pages. Random.Random(40513).sample(range(5,364),12) supplied six random pages to each partition. The rest stressed tables, interrupted paragraphs, embedded profiles, labels, returns and negative controls. Development pages 222, 206, 247, 257, 143, 182, 22, 24, 109, 147, 310, 47. Blind pages 360, 64, 184, 8, 38, 131, 158, 260, 279, 54, 185, 361, 160, 13, 36, 136, 166, 172, 94, 337. Adjacent context allowed. New labels on an exposed book. No cross-corpus claim. The two blind inventories agreed on two overlapping Long Jump relationships. Score each once, giving 115 distinct judgments from 117 submissions. The 68 development judgments are separate.

## Blind score and first failure

| Arm | Discovery P | Discovery R | Correct given offered | Positive recovery | JOIN P / R | Explicit breaks correctly rejected |
|---|---:|---:|---:|---:|---:|---:|
| A | 61/68 | 61/66 | 58/68 | 54/66 | 10/10 · 10/11 | 0/21 |
| B, C, D each | 62/90 | 62/66 | 79/90 | 54/66 | 10/10 · 10/11 | 21/21 |
| B6, C6, D6 each | 63/91 | 63/66 | 79/91 | 54/66 | 10/10 · 10/11 | 21/21 |

Discovery precision is the fraction of offered **labeled** opportunities that are positive. It penalizes offering hard negatives for inspection. The PDF samples are not exhaustive annotations of every emitted pair. No book-wide precision estimate follows. All arms left 21 explicit breaks separate. A proposed none of those breaks for judgment. Its narrower search inflates conditional precision. The 4E thresholds of 99% discovery recall and 98% continuation recall both fail.

For B/C/D, 66 required relationships broke down as follows.

- **54 recovered.** Ten continuations, 37 owner relationships and seven title roles. Four furniture controls were correctly rejected.
- **Four absent.** The p. 8 inset heading, the returns after pp. 13 and 54 sidebars, and a p. 185 table whose heading and target row share one native span. Adding picture and panel candidates surfaced the inset without validating it.
- **Eight offered but rejected.** One disputed continuation and seven ownership links. Six of the latter are enclosing creatures still present above Actions or Traits. These expose a mismatch between a governing entity and an immediate heading. The seventh is the resumed p. 65 feature. Keep first labels and distinguish this from losing the enclosing path altogether.
- **Three silent wrong owners.** On pp. 14, 55 and 65 a grid sidebar, an oath sidebar and a table still govern returning prose. Among 24 negative owner controls, three were accepted and 21 were never offered. Zero silent errors failed.

The ledger uses J for continuity, O for ownership and T for title versus furniture. A reported miss means no proposal. A rejected positive reached the validator. No negative omission receives validation credit.

## Regression and off-panel audit

All 110 supplied 4D decisions and return flags replayed exactly using the current fragments, preserving 74/75 precision and 74/74 recall when supplied. Automatic A found and accepted 69 of those 74 positives. B/C/D found all 74 and accepted 73. They gained five interrupted continuations and lost the earlier pp. 7–8 return. The previous false resumption was absent. Frozen 4B and 4C controls, panel paths and section ends were verified. No corrections propagated into them.

A fourth PDF-only reviewer checked all 25 additional continuations accepted over A. The three expanded arms had the same set. **22 valid and three false** including table-to-prose on pp. 65 and 71 and a link across Hazards on p. 12. This 88% marginal precision is outside the original blind panel. Do not pool it with that sample. It explains why 10/10 blind continuation precision is insufficient evidence.

All 14,943 native references and 14,836 spans were traversed. The serialized document was unchanged, all evaluated endpoint pages matched, and original source and packet/citation hashes held. Physical preservation passes for the available evidence. New packet output was never generated.

## Performance

Same host, single worker, same numerical thread settings. Three fresh processes per arm and 11 timed warm scans over all 364 pages per arm. Cold includes imports, native load, cached evidence, reference index and first traversal. It does not flush OS caches. Cold p95 is the maximum of three observations. Warm excludes index construction and output. Feature preparation was shared once (8.90 s including load and identity checks, peak 414.5 MiB). This is outside the repeated timings.

| Arm | Cold p50/p95 s | Warm p50/p95 ms | Warm pages/s | Peak MiB | Span visits | Duplicate proposals |
|---|---:|---:|---:|---:|---:|---:|
| A | 1.787 / 1.801 | 15.4 / 18.1 | 23,647 | 319.7 | 14,836 | 0 |
| B | 1.839 / 1.852 | 45.6 / 46.0 | 7,990 | 319.4 | 29,605 | 33,802 |
| C | 1.858 / 1.861 | 64.5 / 66.0 | 5,641 | 319.0 | 44,293 | 72,346 |
| D | 1.818 / 1.830 | 29.2 / 31.2 | 12,451 | 319.5 | 14,836 | 2 |

Median reference construction was 70–73 ms. Saving one diagnostic ledger took 8.8–23.5 ms and 1.78–2.68 MB. No per-window text serialization. The 98-line research harness shares one traversal and validator. D omits overlapping scans. B and C respectively could not expose 1,272 and 1,086 immediate links available to D, mostly distant section headings. Those are inferred links, not verified losses. No evidence supports carrying those as authoritative parents. D takes 13.8 ms more than A warm and adds genuine discoveries but no net blind recovery. Do not replace A in production.

## Next decision

Test one constrained change on these disclosed failures. Require a competing continuation to choose one compatible predecessor or abstain. Separate paragraph continuation, nearest heading and governing entity in the evaluation contract. Use native table cells where title and body share a span. Audit newly accepted links and genuine breaks on another source-first panel before qualifying. Retire the window variants from active experimentation. Preserve local evidence only under Projects/.codex/rules-cite-edge-admission/scratch/goal4e (protocol.md, baseline.sha256, frozen.sha256, inventory.sha256, SHA256SUMS, per-arm logs, source reviews, aligned ledgers and scripts).
