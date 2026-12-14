# Goal 4B · Can we trust document ancestry?

**2026-12-13 · No-go for Goal 5.** The candidate fixed the four disclosed clusters but failed a separate PDF-only panel. Preserve the existing packet and citation control. Use the [native interface](https://github.com/Drakosfire/RulesIngestion/blob/582e7cbc1c8a63ac36a6edcb310fd11365c5ab4c/Docs/Workflows/WORKFLOW-Docling-Sections.md) for inspection. Keep inferred paths out of authoritative retrieval, graph construction and execution.

[Prior evidence](GOAL-4.md) · [72 paired judgments and failure ledger](hierarchy-4b.csv) · [Source decision](../../Design/DECISION-Docling.md)

## Frozen gate

| Criterion | Target | Goal 4 control on new panel | Frozen candidate | Result |
|---|---:|---:|---:|---|
| Immediate governing heading | ≥98% | 62/72 | 63/72 (87.5%) | Fail |
| Local path | ≥98% | 49/72 | 53/72 (73.6%) | Fail |
| Complete printed path | ≥95% | 45/72 | 50/72 (69.4%) | Fail |
| Exclusive boundary | ≥95% | 48/58 | 51/58 (87.9%) | Fail |
| Unique expected edges | ≥95% | 68/93 | 76/93 (81.7%) | Fail |
| Original physical evidence preserved | 100% | Frozen | 14,836/14,836 spans and all three artifact hashes | Pass |
| Silent consequential errors | 0 | Already unqualified | At least two distinct wrong-scope clusters affecting 12 anchors | Fail |
| Preserve supported paths | No unexplained losses | 45 correct | 44 retained, 6 gained, 1 lost | Fail |

The trial would have accepted 72/72 full paths, with 50/72 precision, 22 unflagged mismatches and zero abstentions. Immediate and local precision equal their completeness here. No incorrect result was shipped. The state check found conflicts elsewhere in the document but missed all errors on this panel. Do not treat agreement as independent confirmation. Even excluding all duplicate-label penalties would leave wrong scope and an unsafe acceptance policy.

## What improved in development

Start from the [Goal 4 native baseline](GOAL-4.md), including pictures. Retain the publisher-link proxy and frozen outputs. The 99 local labels, 93 full paths and 20 boundaries are disclosed development material. Results are cumulative. Time is the median of three runs on the same workstation with input maps already loaded.

| Added mechanism | Immediate | Local | Full | Ends | Direct publisher links | Seconds | New-panel full, scored after freeze |
|---|---:|---:|---:|---:|---:|---:|---:|
| Saved primary | 95 | 93 | 46 | 17 | 286/288 | Prior result | 45 |
| Equal typography as peer evidence | 95 | 93 | 69 | 18 | 286/288 | 0.097 | 45 |
| Adjacent repeated title | 95 | 93 | 88 | 18 | 286/288 | 0.093 | 46 |
| Raise native depth ceiling | 95 | 95 | 90 | 20 | 286/288 | 0.093 | 49 |
| Predominantly inline style | 98 | 98 | 93 | 20 | 286/288 | 0.094 | 50 |

The peer repair removed 25 spurious outer ancestors. Two lines still had a field in the path until the last step, so only 23 became fully correct immediately. The final remaining local miss was the inline Duration label on p. 29. The unchanged sequence on p. 347 still places Traits under Crab before Crocodile. There is no calibrated blanket assignment rule.

### Cause, source witness and disposition

1. **Peer nesting, p. 326.** Docling gives a bookmark precedence over style. Skeleton at rank 3 and two rank 4 peers share a style. For an unbookmarked heading with a differently named, identically styled bookmarked ancestor, test that ancestor’s rank. This recovered the development family but gained nothing on the new panel. Reject as a general override.
2. **Repeated ancestry, p. 326.** Solar has two native titles on the same page and one printed subject. Preserve both references. Test a non-opening role for the second title only when both match the outline, are consecutive native content items and one encloses the other. This fixed 19 development lines but gained only ID 67 on the new panel. Containers and intervening content break adjacency. Do not collapse names globally.
3. **Subordinate tables, p. 97.** The native level ceiling of six collapsed item and table headings. The existing [Docling heading API](https://docling-project.github.io/docling/usage/heading_levels/) supports a higher maximum. With max_level=100 the same items ranked 7 and tables 10, repairing both ends and paths. The isolated ceiling probe also recovered both table paths without the other changes. In the frozen sequence it gained IDs 21, 22, 37 and 38 but lost 41, where a repeated caption became a separate nested title. Retain the option for diagnostics only.
4. **Subtitle and fields, pp. 35, 109 and 326.** Original layout classification labelled descriptive text and short stat fields as headings. Styles survived in the PDF. Count lines beginning with a style followed by a different face at the same size (within 0.1 pt). When these occurrences exceed that style’s heading count, test suppressing unbookmarked openings while retaining their source objects. The subtitle style occurred 102 times inline versus 70 headings. One field style occurred 2,845 times versus nine headings. This fixed the remaining three development full-path misses and gained ID 19. Frequency cannot establish the function of an individual label.

The experiment used no title or page overrides. The existing native ranker, picture traversal and prior chunker comparison covered the available ordered hierarchy. An outline supplies destinations, and the serializer supplies rendering. Neither supplies the end of an inset block, a missing caption reference or a noncontiguous section. No new layout parser, table grammar or inference service was added.

## Independent panel and first losses

Three independent reviewers received the PDF, physical page numbers, nearby context and neutral inventory instructions. Each selected six anchors per page before seeing results. Their 72 labels and physical joins were sealed before trial scoring. These are new judgments on previously exposed SRD material. There are no completely untouched SRD rules pages. The sample is purposive, clustered and too small to certify any layout. This negative result needs no universal claim.

| Page | Layout | Immediate /6 | Local /6 | Full /6 | First failure or limitation |
|---:|---|---:|---:|---:|---|
| 19 | Character creation, list, column continuation | 6 | 6 | 6 | End labels contested, see below |
| 24 | Sidebar and starting equipment | 6 | 4 | 4 | Reading order puts the sidebar and grid under surrounding prose. The sidebar’s outer subject is a reviewer inference. |
| 36 | Class progression | 6 | 5 | 5 | Full-width grid enters the hierarchy inside an earlier column’s class-entry subsection |
| 39 | Continued spell lists | 6 | 6 | 6 | Passage scope only. Row transcription is separate. |
| 46 | Subclass, spell and resistance tables | 5 | 5 | 5 | Repeated feature caption introduces an extra ancestry step |
| 95 | Equipment grid split across columns | 0 | 0 | 0 | Two table objects inherit Ammunition, although the grid lists many items. Six rows share this error. |
| 112 | Spells and list content | 6 | 0 | 0 | Animated Object from p. 109 remains open across six unrelated spells |
| 178 | Glossary and subordinate grids | 5 | 5 | 5 | Carrying Capacity becomes its own child, the only previously correct full path lost |
| 185 | Glossary, list and food table | 5 | 5 | 5 | Printed table title absent from the governing path |
| 222 | Magic item, embedded profile | 5 | 5 | 5 | Giant Fly survives as ordinary text inside a picture. Rank changes cannot recover an absent heading. |
| 259 | Repeated creature titles and actions | 6 | 6 | 3 | Three paths duplicate a subject across containers |
| 307 | Adjacent creature statblocks | 6 | 6 | 6 | Six lines sample five distinct closing boundaries |

**Scoring.** Compare normalized case-folded alphanumeric titles. Immediate means leaf. Local requires the last two headings. Score the full path exactly including the root chapter and any extra repeated ancestor. This local rubric differs from the earlier variable-length labels. Each unique expected edge is identified by its entire printed prefix including root. All applicable lines must match that prefix. Extra descendants are penalized by the full path score. Six rows can therefore fail full ancestry without losing their two valid prefix edges. The boundary score uses one distinct expected leaf path with a known exclusive next heading, requiring the correct leaf and closing title for every applicable anchor. This tests closing labels, not byte-exact end positions. Eight anchors lacked a reliable end. Unknown or disputed assignments count as misses when a reference exists.

The frozen 51/58 boundary score includes two apparent reviewer mistakes. PDF order places Choose Starting Equipment before Choose a Species (ID 6). ID 2 appears to confuse a child opening with a peer boundary. In contrast, the candidate incorrectly skipped Polar Land on p. 46 (ID 21). Even granting two additional matches would yield only 53/58. Preserve first-pass labels for audit. The p. 39 reference included an inaccurate special marker for Animate Dead. The spell title and header uniquely identify its table. No rule text was repaired or credited.

**Alignment.** 67 anchors matched their printed fragments directly. Five manual source joins were necessary before scoring. IDs 12 and 14 use tables 46 and 51, IDs 21 and 22 use split row text 1046 and 1065, and ID 24 uses table 70. These joins exist only in evaluation. The panel contains 72 anchors and 68 distinct native items. Repeated table rows are individual consequences, never independent structural evidence.

## Retained design and removal

- Preserve the Goal 4 control using the same raw Docling export and picture traversal. Use bookmarks plus typography, numbering off, original ceiling six. Keep typography alone for comparison. Do not replace packets or assign ownership from either view.
- [PR #36](https://github.com/Drakosfire/RulesIngestion/pull/36) replaces the binary difference helper with an inspection result. Observed means an explicit matching publisher edge. Inferred means compatible paths without that witness. Conflicting means disagreement or a contradicted publisher link. Unresolved means no enclosing evidence. Keep the common local suffix below the disputed edge, both alternatives and separate boundary flags. Observed direct links never certify the entire path.
- The four correction mechanisms stay in frozen research receipts only. No runtime path or dependency was added for them. The previous packet heading checks, outline tools and continuation handling still have active or historical reproduction consumers. Keep them until a proven successor preserves the physical witnesses. The independent removal of duplicate heading scans remains in [PR #37](https://github.com/Drakosfire/RulesIngestion/pull/37).
- The trial retained all 14,943 references, 14,836 physical spans and 250 table/index objects. Native document serialization was identical before and after. The three Goal 1 artifact hashes were verified. This establishes preservation of available evidence, not completeness against print.
- Building both diagnostic candidate indexes and inspecting the full book took 0.209 s excluding load (about 1,740 pages/s). Peak evaluation RSS was 355 MiB including comparison data. The Goal 4 time of 0.838 s includes loading and is not a comparable timing. Reproducing the new native ranks used about six seconds for PDF lines plus 1.03 s for combined ranks or 0.71 s for style. No full conversion, paid inference, retrieval or Writer ran.

## Decision to revisit

Keep Goal 5 closed. Require evidence that a source can express an interruption and return to the surrounding section, distinguish an embedded record from the enclosing chapter, and attach a table to its explicit governing passage. Test conflicts where both rankers share the same error, including apparently clean examples. Preserve correct local evidence and hold unknown outer context. A new frozen independent panel is required for a positive decision. Execution and portability remain separate.

The local Projects directory .codex/rules-cite-edge-admission/scratch/goal4b/ retains protocol.md, frozen.sha256, candidate.sha256, the reviewer inventories, sealed.json, attribution.log, gate.py, audit.json and SHA256SUMS. Original sources and expected answers stay local. The paired CSV exposes IDs and scores only.
