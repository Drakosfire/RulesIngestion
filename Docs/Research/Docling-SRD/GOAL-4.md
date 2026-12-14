# Native section hierarchy · Goal 4

**2026-12-13 · Diagnostic use only.** Keep the packet control. Index observed Docling references and inferred heading intervals separately. Use bookmarks with typography as the primary view, typography alone as a disagreement check and numbering off. Do not publish either view as ownership.

[Configuration and snapshot identities](README.md) · [99 reviewed lines](structural-checks.csv) · [Native interface](https://github.com/Drakosfire/RulesIngestion/blob/39ae748f8359d0ab1998698bd6d9fb89ba0c7995/Docs/Workflows/WORKFLOW-Docling-Sections.md) · [Decision](../../Design/DECISION-Docling.md)

## What is native

The saved document supplies ordered objects, parent and child references, page furniture, physical provenance, text ranges, boxes, table cells and spans, picture children and explicit caption and footnote references when present. All 250 SRD table objects have **zero caption and footnote links** in this export. Absence of a link cannot establish absence of a printed note. Preserve captions, notes and diagrams for source review. Keep original physical spans even when an enclosing title starts earlier.

[Docling heading levels](https://docling-project.github.io/docling/usage/heading_levels/) supply ranks. The [hierarchical chunker](https://docling-project.github.io/docling/concepts/chunking/) retains lower-numbered open headings and closes equal or deeper ranks in native order. It exposes strings for heading paths and source items for emitted content. Its default serializer omits picture children. With picture traversal enabled, 10,573 distinct item references appeared versus 7,530 by default. Both reached all 250 table/index objects and 543 list items. The picture-aware arm still omitted 71 ordinary text IDs, excluding headings and containers. Omission from chunk metadata alone does not prove lost text.

The hybrid chunker splits or merges hierarchical chunks to fit a tokenizer. It adds no independent ancestry evidence. No tokenizer run was needed. Core 2.109.0 also has a private _hierarchize method. It moves nodes, skips descendants of floating objects and restarts traversal after moves. It would alter containment and miss nested cases. The archived Mark III outline filler works by page, and cannot resolve boundaries inside one page. The reviewed alternatives cannot supply stable heading IDs, inclusive starts and exclusive ends on every original item without rendering or rewriting the source.

[PR #36](https://github.com/Drakosfire/RulesIngestion/pull/36) therefore adds a read-only index. It uses native traversal including groups, pictures and furniture. Each body item gets the open heading references. Each heading closes at the next equal or shallower heading, or end of document. No title matching, layout inference, tokenization or Markdown parsing is required. Every shared path matched Docling's picture-aware chunker (10,573/10,573 by heading strings). This is implementation agreement only.

## Paired results

Use the same 99 resolvable lines and 61 regions as Goal 2. Keep three context-limited lines excluded as before. These examples were already disclosed. No new blind qualification occurred.

| View | Immediate heading /99 | Reviewed local path /99 | Complete local regions /61 | Full path /93 |
|---|---:|---:|---:|---:|
| Saved packet control | 93 | 83 | 46 | Outside its contract |
| Docling default traversal, bookmarks and style | 71 | 67 | 52 | 48 |
| Same levels with picture traversal | 95 | 93 | 55 | 46 |
| Reference index with those levels | 95 | 93 | 55 | 46 |
| Same index with style only | 95 | 93 | 55 | 69 |

The leaf test compares the last heading string. A local match requires the entire previously reviewed path at the end of the heading chain. Additional outer ancestors can still be wrong. Regions require every scored line. Full paths require exact titles from the publisher's top section through the reviewed subject and subsection. Use the four inventoried windows (35, 97, 249, 326) where outer context is established. The other six lines have no full-path label. The control intentionally records local scope only. A missing path counts as a miss. Local gains over control were five lines on p. 35, two on p. 249 and three on p. 326, with no local loss. Default traversal missed 24 lines on p. 326, concentrated in a few regions.

The strict full-path rubric combines publisher outline titles with the earlier PDF inventories, normalizing the A–Z dash to the export spelling. Prefixes are Classes / Bard (plus Bard Spell List for spell tables), Equipment / Adventuring Gear, Magic Items / Magic Items A-Z and Monsters A-Z (plus Skeletons for that family). Each continues with the reviewed local path. Two Solar titles remain two source IDs, but the inventory identifies one governing subject. The strict score penalizes duplicate ancestry. These are development measurements with a new rubric, not independent gold.

| Diagnostic | Measurement | Limit |
|---|---|---|
| Governing heading classification | All 20 selected section starts were labelled headings. Three known field labels and one subtitle were also labelled headings, giving 20/24 correct role decisions on that challenge set. | Deliberately selected errors and known openers. No estimate of book-wide detection recall. |
| Relative depth | All four College of Lore feature titles rank below the subclass. Both item/table pairs tie. Skeleton ranks above two peer creatures. | Rank alone cannot distinguish subject, field and caption. |
| Exclusive section ends | 17/20 primary, 18/20 style only | Both close two item entries at their table titles. Only the primary keeps Skeleton open into its two peers. |
| Membership with pictures | 90/93 ordinary text, 1/2 list items, 2/4 native tables have the reviewed local path. | Both item tables have the correct leaf title. A missing parent still fails. |
| Cross-page checks | Local path correct in 3/3 targeted continuations, full chain correct in 2/3. | Glyph of Warding has an unrelated outer creature. These are three examples, not a corpus rate. |

For the 20 boundary checks, these are the expected exclusive end IDs (all under #/texts). Each first ID is also a positive heading example.

```text
819→820 820→821 821→834 824→826 826→828 828→831 831→834
2424→2427 2440→2444 3747→3762
7207→7213 7213→7216 7216→7221 7221→7227 7227→7230
11468→11487 11484→11487 11487→11502 11502→11518 11518→11547
```

## Where the relationships fail first

| Physical page | First observed loss | Consequence |
|---|---|---|
| 29 | Duration is an inline label in 658. The following list member 659 inherits the earlier heading. | Neither configuration supplies the required subsection. |
| 35 | The subtitle 822 has a heading label. | Paragraph 823 gets an extra owner. Cutting Words 826 correctly sits under 821. |
| 97 | Titles 2426 and 2443 rank as peers of 2424 and 2440. The grids have no caption links. | Both item parents close early. Preserve table IDs 141 and 142. |
| 109 | AC 15 at 2792 is already a section header. | Statistics inherit a field. Actions can still have the correct local path. |
| 136–137 | Native paragraph 3757 contains both physical spans. Level 4 Giant Insect remains open above level 6 Glyph of Warding. | The physical join is valid, the extra ancestor is false. |
| 248–249 | Page-local packet construction loses the preceding title. | Native order retains Talisman of Pure Good for the two opening lines. |
| 325–326 | Default traversal skips Skeleton inside picture 184. With pictures enabled, 11468 is shallower than its peers. Fields 11498 and 11513 remain headings. | Opening Actions recovers its prior-page parent. Two later creatures wrongly inherit Skeleton. Repeated Solar headings create duplicate ancestry. |
| 347 | Native Traits 12716 precedes Crocodile 12717. | The rank walk leaves Traits under Crab. The later paragraph 12732 lacks its printed subsection. Preserve the conflict for review. |

The 47 strict primary errors comprise the subtitle (1), missing table parents (2), extra Skeleton ancestor (25, including both field errors) and duplicate Solar (19). All 23 strict style-only gains came from the same family. No service should infer a universal style preference from this cluster.

## Why retain both signals

On 288 direct publisher parent/child pairs with unique normalized page/title matches at both ends, the primary view preserved 286 immediate parents versus 268 for style alone. Both contained 286 somewhere in the ancestry. The outline is an input to the primary configuration. This checks fidelity to the publisher, not independent correctness.

Comparing both ranks changed 627 item paths and 28 section ends, touching 650 distinct IDs. It flagged 25 of 47 strict misses, all in one cluster. **22 strict misses had no disagreement.** Agreement does not establish correctness. Never automatically merge repeated titles, reorder regions, or use a conflict as a positive owner assignment. Keep both suggestions and hold disputed relationships.

## Cost, removal and reproduction

Single local observations on the Goal 1 workstation with one process, Python 3.13.1 and core 2.109.0. Times exclude interpreter startup and import. Use saved ranks from the [earlier probe](README.md). No layout conversion, inference, retrieval or extraction ran.

| Operation | Elapsed | Throughput | Peak process RSS |
|---|---:|---:|---:|
| Hierarchical chunks, default | 0.827 s | 440 pages/s | 329 MiB |
| Hierarchical chunks, pictures enabled | 0.961 s | 379 pages/s | 330 MiB |
| Native reference index, primary | 0.049 s | ~7,375 pages/s | 316 MiB for paired process |
| Load source and ranks, both indexes and disagreement set | 0.838 s | 434 pages/s | 316 MiB |

The second index and comparison added 0.032 s. The optional compact trace of 14,943 references including root, ancestor IDs, section ends and flags occupied 1,160,278 bytes. Production storage is unchanged. These stages emit different artifacts. The index avoids text production and cannot replace the timed 224 s packet workflow by itself.

[PR #37](https://github.com/Drakosfire/RulesIngestion/pull/37) removes repeated visible-line scans from physical heading lookup and the duplicate section vocabulary. It indexes local witnesses by complete path, excluding copied titles. With saved source dictionaries already loaded, median review construction fell from 0.231 to 0.079 s over three paired observations. All 3,207 packet heading checks agreed. The 364-page physical manifest matched its original SHA-256, also in a temporary merge with [PR #35](https://github.com/Drakosfire/RulesIngestion/pull/35). Packet and citation hashes remain unchanged. No runtime dependency was added.

1. Pin the PDF and JSON hashes in the survey. Verify both saved assignment files by digest. Use check2.158.0.json / no_number (bd0f091f5fc920e2c65f30ef9ffea61dfea7b6a675248e832648289c0b579099) and runs2.158.0.json / style (e1952c3c91bc2363784f7787fde2de196f50b269ee7e3b3fa1e07a8159e8fdf0). Apply both level maps separately to one immutable snapshot through the index.
2. For the native chunk comparison only, apply the primary ranks on a copy. Run HierarchicalChunker first with defaults, then with the same ChunkingSerializerProvider changing only serializer.params.traverse_pictures to true. Inspect meta.doc_items by self_ref and meta.headings. Measure paths without parsing rendered Markdown.
3. Use the first content witness in the prior ownership ledger, never a candidate heading as the answer. The p. 80 dash at control line 71 needed an explicit evaluation-only alignment to text 1955 between 1954 and 1956. Verify text by physical slice, allowing list markers. Compare table IDs to Goal 1 grid evidence. The CSV records binary matches and leaves unscored full paths blank. Keep expected answers out of the interface.
4. Local receipts under Projects at .codex/rules-cite-edge-admission/scratch/goal4/ include native.py, score.py, metrics.py, agree.py, bench.py, audit.json, refs.json, lookup.py, confirm.py and SHA256SUMS. Control packets, citations and the PDF remain with their respective snapshots.

**Goal 5** owns previous-page rendering, projection costs and byte-equivalence. Keep the packet adapter's fixed heading spelling and continuation workarounds until equivalent witnesses exist. Archived outline, run-in and TOC functions still have historical runner or validation callers. No unused runtime dependency was identified. The chunking extras were isolated to this study. **Goal 6** owns field roles, inline labels, controlling subjects, conflicts, physical origin checks and fresh independent review. All examples here are disclosed.
