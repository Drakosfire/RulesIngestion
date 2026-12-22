# Docling for rulebooks · evidence and limitations

[3D retrieval and physical binding audit](PRECISION-3D.md) · Keep the saved source while testing missing relationships.

Research snapshot, 2026-12-13. [Decision and replacement test](../../Design/DECISION-Docling.md) · [Per-page heading measurements](heading-summary.csv)

**The important distinction is between four different questions.** Did the converter find the title? How deep is it? What content belongs under it? Which rule governs the claim? Each requires its own measurement. The saved SRD answers much of the first question. Native Docling can help with the second. The last two remain open.

## What the tool gives us

[Original Goal 3 and existing rule evaluators](../../../evals/semantic_lifting/srd_effects/PRIOR-WORK.md) · Check the frozen graph, automatic proposals and handwritten behavior before new extraction.

The following are upstream capabilities. Only the measurements below were tested here. Online documentation evolves. Check the installed packages before adopting a setting.

| Stage | Available upstream | Decision for rules |
|---|---|---|
| Input | [Format matrix](https://docling-project.github.io/docling/usage/supported_formats/) covers PDFs, images, office documents, HTML, Markdown and additional structured formats. Backends differ. | Start with the paginated PDF for this proof. Importing existing Markdown cannot restore discarded page coordinates. |
| PDF decoding and OCR | [Pipeline options](https://docling-project.github.io/docling/reference/pipeline_options/) expose PDF backends, OCR engines, languages, bitmap thresholds and full-page OCR. Digital text and scanned regions can need different treatment. | The historical [SRD converter](../../../scripts/run_mark3_docling.py) used CPU and disabled OCR. Inspect missing regions against print before testing OCR. Measure duplicate text, signed numbers, dice notation and reading order. |
| Layout and assembly | The [standard pipeline](https://github.com/docling-project/docling) classifies regions, organizes reading order and assembles paragraphs, headings, lists, pictures, tables and associated material. Layout and table recognition can run learned models locally. | Keep region labels as observations. Reproducible replay of saved results does not imply that PDF conversion is purely deterministic. Inspect column switches and interrupted blocks. |
| Tables | [Table structure options](https://docling-project.github.io/docling/reference/pipeline_options/) include TableFormer speed/accuracy modes and cell matching with PDF text. Native cells carry offsets, spans and header flags. | Keep the grid and render HTML. Compare header paths, row groups, units, empty cells and governing notes with the PDF. A grid can serialize perfectly after cells were merged incorrectly upstream. |
| Document representation | [DoclingDocument](https://docling-project.github.io/docling/concepts/docling_document/) holds typed items, body and furniture, group and item references, containment, captions, page provenance, boxes and character spans where supplied. | Save native JSON. Walk picture children and inspect siblings. Keep all provenance entries. Locate by snapshot, item, page and span. Treat groups without direct provenance as containers. |
| Heading hierarchy | [Heading analysis](https://docling-project.github.io/docling/usage/heading_levels/) can use PDF bookmarks, numbering and visual style. It is optional. | Test on an isolated copy. Levels can change without correcting order or binding paragraphs to the right owner. See the replay below. |
| Enrichment | [Optional stages](https://docling-project.github.io/docling/usage/enrichments/) can handle formulas, code, picture classification and description. Other pipelines include vision-language conversion. | Test only against a demonstrated loss. Keep generated descriptions separate from quoted evidence. Neither a caption nor a transcription proves a formula was interpreted correctly. |
| Export and retrieval | Native JSON, Markdown, HTML and text serve different consumers. [Hierarchical and hybrid chunking](https://docling-project.github.io/docling/concepts/chunking/) can retain contextual metadata and split or merge around tokenizer constraints. | Use page-addressable packets for citations. Test chunkers downstream after heading accuracy is known. An erroneous heading can be repeated across many chunks. |
| Operations | [Advanced options](https://docling-project.github.io/docling/usage/advanced_options/) cover local artifacts, accelerators, threads and remote services. Pipeline options also expose batching and page retention. | Cache dependencies and weights on Projects. Pin versions and hashes. Prestage artifacts for offline runs. Keep remote stages disabled for local comparisons. Check each model and backend license separately from the [MIT code license](https://github.com/docling-project/docling/blob/main/LICENSE). |

## Where the SRD evidence survives

The earlier Goal 1 inventory compared the saved document to the unchanged [packet adapter](../../../scripts/prepare_docling_rules.py) and [citation builder](../../../scripts/docling_review_bundles.py) at RulesIngestion revision `ad7a35cf8dbc8af7c98f016190aef590d2fa965f`.

| Observation on 364 physical pages | What it establishes | What it leaves open |
|---|---|---|
| 14,942 non-root objects, 13,996 text items, 80 cross-page text items | The native tree is traversable. One item can have multiple physical sources. | A single page per item loses continuation evidence. |
| 13,614/13,617 body text-page pairs matched after normalization. Three more matched after removing code fences. | The projection includes the observed text under this presence test. | Missing material in the original conversion, duplicates, swapped order or wrong context can pass. |
| 322 pictures, 3,235 nested texts on 109 pages | Skipping children risks losing substantial evidence. On pp. 337 and 356 the fields for two childless pictures survived in sibling code. | An image placeholder alone cannot diagnose omission. |
| 244 ordinary grids matched through HTML. Six one-cell fallbacks occurred twice on p. 271 and once each on pp. 274, 280, 310 and 319. | Test ordinary cells and grouped fallback content separately. | Check printed columns and notes independently. See the [dedicated table study](../../Learnings/SRD-Cache-and-Tables/tables.md). |
| All 3,143 section headers were level 1. Parents were body for 2,942, pictures for 192 and groups for nine. Zero section headers had children. | The observed containment tree does not provide section scope. | How many are real headings, and which passages each governs. |

The subsequent ownership overlay improved four disclosed examples but scored **82/99** against **83/99** for the unchanged adapter in blind review. Retain the control. These scores predate the following probe and cannot rank its configurations.

## Can Docling itself recover hierarchy?

Yes, it can infer depth. The tested builds disable this stage by default. The saved document lacks the font, weight and color evidence we wanted. The original PDF contains outlines and text spans, with no tagged structure tree found. We could recover extra signals without running the book through conversion again.

| Signal | Source needed | Observed limitation |
|---|---|---|
| Numbering | Heading strings in saved JSON | Only five headings moved off level 1 when used alone. This counts changes, not marker matches. |
| Bookmarks | PDF outline or saved equivalent | 520 entries including one root without a destination, 188 destination pages. 477 distinct normalized page/title keys matched 616 heading instances. Repeated titles such as Solar make that ambiguous. |
| Style | Parsed PDF text-line cells or retained equivalents | Different roles share styles. Size alone loses distinctions. Local font conventions need testing in each document. |
| Semantic owner | Reviewed scope against the original source | The correct parent can span columns or pages. A field mistaken for a title can still receive a plausible level. |

The [native heading stage](https://docling-project.github.io/docling/usage/heading_levels/) prioritizes confident bookmarks, then numbering, then style. It can promote a list item and writes levels in place. The result does not automatically supply a semantic ownership tree. Existing [outline scope logic](../../../extraction/pdf_outline_scope.py) is a separate downstream operation.

### Paired replay

Use Python 3.13.1, docling-parse 7.28.0 and the following [2.153.0](https://pypi.org/project/docling-slim/2.153.0/) and [2.158.0](https://pypi.org/project/docling-slim/2.158.0/) package combinations. These are replay environments. The PDF and native snapshot stayed fixed.

| docling-slim / core | Signals enabled | L1 | L2 | L3 | L4 | L5 | L6 |
|---|---|---:|---:|---:|---:|---:|---:|
| Saved control | Off | 3,143 | 0 | 0 | 0 | 0 | 0 |
| Both pairs | Numbering | 3,138 | 5 | 0 | 0 | 0 | 0 |
| Both pairs | Bookmarks | 2,671 | 319 | 153 | 0 | 0 | 0 |
| Both pairs | Style | 14 | 241 | 4 | 329 | 214 | 2,341 |
| 2.153.0 / 2.108.0 | All | 15 | 349 | 154 | 152 | 146 | 2,327 |
| 2.158.0 / 2.109.0 | All | 1,710 | 324 | 823 | 1 | 181 | 104 |
| 2.158.0 / 2.109.0 | Bookmarks and style | 14 | 344 | 154 | 152 | 151 | 2,328 |

**2,547 of 3,143 levels changed between package pairs with all signals on.** Both dependencies changed, so that comparison alone cannot isolate causality. Holding the second pair fixed and disabling numbering changed **2,553 levels across 357 pages**. In the second build the heading implementation aligns style ranks with numbering. A few markers can therefore influence unrelated headings. These are sensitivity measurements. No accuracy percentage follows from them.

| Physical page and reading order | 2.153 all | 2.158 all | 2.158 without numbering | Implication |
|---|---|---|---|---|
| 35 · College of Lore → Cutting Words | 3 → 6 | 3 → 1 | 3 → 6 | The newer combined setting puts the feature above its subclass. |
| 97 · Druidic Focus (Varies) → Druidic Focuses | 6 → 6 | 1 → 5 | 6 → 6 | Equal levels can hide a relationship between an entry and a table. Check the printed roles. |
| 326 · Warhorse Skeleton → Vulnerabilities Bludgeoning → Actions | 4 → 6 → 6 | 1 → 6 → 3 | 4 → 6 → 6 | Actions is below the title in every arm. The vulnerability field remains a heading in every arm. |
| 347 · Traits precedes Crocodile in extracted order | Order retained | Order retained | Order retained | Depth cannot reorder an already misplaced block. |

A separate [PyMuPDF span inspection](https://pymupdf.readthedocs.io/en/latest/json-schema.html) aligned normalized text for all 3,143 headings. For example, 1,370 red 12 pt Gill Sans SemiBold headings and 670 red 12 pt Gill Sans headings share size and color. Among 330 red 14.8 pt semibold headings, 232 matched depth-three outline titles, 78 depth-four and 20 neither. Nine small Optima Bold labels included fields such as AC 15. These observations suggest style can help distinguish roles. Hard-coding these fonts would fit the book and undermine portability.

**Integration hazard.** The adapter at [lines 55–88](https://github.com/Drakosfire/RulesIngestion/blob/ad7a35cf8dbc8af7c98f016190aef590d2fa965f/scripts/prepare_docling_rules.py#L55-L88) tests for literal `## ` headings. A deeper Markdown heading can bypass continuation checks. Compare native references and levels through to the final citation bundle before changing conversion defaults.

### Reproducing the measurements

- PDF `SRD_CC_v5.2.1.pdf` SHA-256 `8974902d109d6e63672d7c490bde9ccf052410503d9cfa768237154fbc5e3d87`
- Native `docling-1-364.json` SHA-256 `cada40ad993b6abd7f4d14cfae7b041d8b064ceb101b165423248bbb2413af6f`

1. Load the original PDF with DoclingPdfParser. Read get_table_of_contents through extract_outline_from_docling_parse. Retain text-line cells for pages 1–364. Skip character cells, word cells, shapes, bitmaps and their bytes. The probe saw 41,058 lines.
2. Load a fresh DoclingDocument from the saved JSON for each arm. Configure HeadingHierarchyOptions with enabled true and the three use_bookmarks, use_numbering and use_style switches as listed. Call HeadingHierarchyModel.assign_heading_levels with parsed_pages for style and outline for bookmarks. This is a version-sensitive stage API. No OCR, layout, table inference or LLM ran.
3. Collect section_header items by self_ref. Assert matching page and text across arms before comparing levels. Count by first physical provenance page. Report additions or removals separately if a future build promotes items.
4. For the independent style check, convert each box to PDF top-left coordinates. Select spans whose centers fall inside. Compare concatenated text and title after NFKC normalization, case folding and dropping non-alphanumerics. Weight font, size rounded to 0.1 pt and color by character count. Match outline titles by normalized key and page. This check ignores punctuation and cannot establish symbol fidelity.
5. The [CSV](heading-summary.csv) contains counts per page. style_aligned measures normalized span matches, outline_title_present counts heading occurrences with a matching title, version_changed compares both all-signal arms and numbering_toggle_changed compares the last two rows. It contains no source passages.

## Performance and next decision

On the Ryzen 9 9950X, one worker, Goal 1 interleaved four runs per arm. Subsequent medians were 1.802 s and 319 MiB peak for load/traversal/fingerprinting versus 224.465 s and 372.1 MiB for packet production including citations and files. One profile attributed 166.13 s to Markdown with HTML tables. These stages do different work. Neither measures PDF conversion.

In the separate hierarchy probe, materializing PDF lines took about six seconds and assigning levels about one second per all-signal run. These single observations exclude setup and serialization. Rebenchmark the whole path under the same limits before drawing a speed conclusion.

## Goal 3 · Adapter boundary

**Decision.** Keep native packet levels unchanged. Use the saved bookmarks-plus-style result only for independent hierarchy analysis. No new OCR, layout, table inference, paid extraction or full-book conversion ran.

### What the signals can distinguish

The following joins use the saved item references from the 2.158.0 replay. A 1 in the outline-only arm may be an unchanged default.

| Page and item | Outline only | Style only | Combined without numbering | Interpretation against earlier PDF review |
|---|---:|---:|---:|---|
| 35 · 821 College of Lore | 3 | 5 | 3 | Bookmark depth places the title above item 826, Cutting Words at 6. The enclosing subject still has to survive projection. |
| 97 · 2424 and 2426 | 1, 1 | 6, 6 | 6, 6 | Depth alone cannot attach the table to its parent item. |
| 109 · 2792 AC 15 | 1 | 6 | 6 | A printed field remains classified as a section. |
| 326 · 11487, 11498, 11500 | 1, 1, 1 | 4, 6, 6 | 4, 6, 6 | The creature sits above Actions, but a vulnerability field has equal rank to Actions. |
| 347 · 12716 and 12717 | 1, 2 | 6, 4 | 6, 2 | Traits still precedes Crocodile. Changing rank cannot repair the order. |

### Check the actual packet boundary

Use the original adapter at `ad7a35c` with core 2.108.0. On a copy, join the saved no-numbering levels to native headings by reference and assert page and text equality. Change only the level, then run packet preparation on physical pages 35, 97, 108–109, 136–137, 249, 325–326 and 346–347. Restrict the saved control packets to those same pages and rebuild the control manifest with that context. This excludes proofs from outside the comparison window.

| Evidence on these 11 targeted pages | Flat | Deeper headings |
|---|---:|---:|
| Local nonblank lines | 514 | 514 |
| Local lines with nonempty structural paths | 508 | 0 |
| Copied headings from earlier physical pages | 6 | 0 |
| Copied headings with origin available in this subset | 4 | 0 |
| Review bundles | 37 | 0 |

All local lines matched in order after stripping heading markers and excluding copied headings. The adapter searches for literal level-two Markdown markers when carrying creature and spell titles and setting structural paths. The review builder also relies on that spelling for physical heading witnesses and feature proofs. On p. 326 the opening Actions lost the Skeleton origin on p. 325. On p. 137 Glyph of Warding lost its p. 136 witness. These are targeted failures, not a book-wide accuracy estimate.

### Removal check

[PR #35](https://github.com/Drakosfire/RulesIngestion/pull/35) passes native text items, parents, spans and boxes directly to citation review. Compare with the original full dictionary using the same 364 saved packets and citation maps. Serialize with the original indentation, UTF-8 and final newline. Both manifests matched the saved 5,114,249 bytes, SHA-256 `c9910055ce19976877fab181f04814bf829765a3a444fd5cb97c17783236a0d3`. Seven focused tests passed on each of core 2.108.0 and 2.109.0.

Three local observations per arm on core 2.108.0, native first, measured only manifest construction including input preparation. Native took 0.2042, 0.2070 and 0.2044 s. Dictionary took 0.5124, 0.5168 and 0.5302 s. The median saving was 0.3124 s. End-to-end speed remains unmeasured for this change. Retain rendering optimization for Goal 5.

Local records under Projects at `.codex/rules-cite-edge-admission/scratch/goal3/` include probe.py, probe.log, verify.py, verify.log, tests.log, core109.log and SHA256SUMS. The sibling hierarchy-survey directory holds the source level assignments. No new ownership score is claimed.

**Goal 4 questions.** Can native references connect a subsection to its enclosing title without using Markdown depth as the owner? What evidence distinguishes a field from a section and an item from its table? Which order conflicts require an explicit hold? Preserve physical origins and test repeated titles. Leave ownership acceptance to Goal 6.

[Docling evaluation](https://github.com/docling-project/docling-eval/blob/main/docs/OmniDocBench_benchmarks.md) and [OmniDocBench](https://github.com/opendatalab/OmniDocBench/blob/main/README.md) help shortlist alternatives for text, layout and tables. They cannot establish SRD ownership or citation fidelity. A PDF span reader is a plausible supplement for lost typography. A converter such as [Marker](https://github.com/datalab-to/marker/blob/master/README.md) would have to compete from the original PDF under the [replacement test](../../Design/DECISION-Docling.md). Neither has been qualified as a replacement.
