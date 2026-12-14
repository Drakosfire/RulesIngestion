# Goal 4G · Embedded starts and unsafe inheritance

**2026-12-13 · Reject automatic scope changes.** The title evidence is useful for inspection. The end rule is unsafe. Retain the verified export, [4F index](GOAL-4F.md) and packet control. No change to production, graph or extraction. Goal 5 stays held.

## First loss before repair

[All 13 disagreements](classify-4g.csv) use the original 4F anchors. Seven paths already contained the required structure (pp. 45, 207). Defer subject selection to Goal 6. Two ancestry failures involved a later heading on p. 24 and a table header on p. 220. The floating p. 62 table was explicitly ambiguous. None first failed paragraph continuity. Only three needed boundary recovery.

- On p. 17 the sidebar title is text 343. A matching panel label supports a separate start before 344.
- On p. 329 text 11673 contains two Spy titles. Separate offsets [0,3) and [4,7) preserve both levels.
- On p. 345 text 12605 is one 283-character code item with one physical box. Its opener matches the 14.8 pt profile style and its last span uses 9 pt body type. The source PDF confirms Blood Hawk at [0,10). The trial stops Black Bear inheritance and carries this record into Traits, Pack Tactics, Actions and Beak on p. 346, ending before Boar. Bat is another positive. Badger's body-only code does not open a new record.

These are development observations. Subject accuracy was not rescored.

## Frozen comparison

Use all 364 pages, unchanged 4F D stage 7 and cached first/last style and panel witnesses. Native JSON supplies labels, references, table cells, geometry and provenance. The style cache comes from the matching PDF. Only ambiguous runs require reading native PDF spans again. No conversion, OCR, model calls, tokens or provider charges.

Both arms infer candidate styles from at least ten heading occurrences, ≥70% heading share among nonempty texts starting in that style and ≥50% distinct normalized titles among those headings. The control emits whole native headings in those families. The trial also checks matching boxed labels, aligns contiguous heading runs inside item boxes with exact text substrings, and accepts an otherwise unrepresented full-width first table cell followed by a full-width second row. Same-page identical table titles retain alias candidates. First-cell-only detection was rejected in development because flattened column text opened false records. The thresholds are experimental.

[Paired starts](boundaries-4g.csv) use half-open character offsets relative to the fragment or first cell. Keep the original reference, provenance index, box and physical page. Use the cached 4E span corrections where applicable. The final title starts the local scope until another candidate appears or the matching panel ends. A failed alignment retains the original path and competing PDF runs and blocks inheritance. An injected unmatched span held through the following fields and reset at the next record. No natural hold triggered, so zero unnecessary abstentions were observed and conflict sensitivity remains unknown. An unsupported end can still pass silently.

## Independent inventory

Three independent reviewers saw only assigned PDF pages and instructions after the [freeze](protocol-4g.md). Count exact normalized titles by page and multiplicity. Include distinct printed outer and inner titles, exclude repeated role labels, inline fields, table captions and furniture. Correct title text alone cannot certify its end. Reviewers reported approximately 10, 20 and 9 seconds of source inspection respectively (39 seconds total, excluding orchestration and reconciliation). All pages were previously exposed. Mixed cases were intentionally sampled alongside ordinary pages and negative regions. Labels are fresh, source is not unseen.

| Panel | Gold | Control TP / FP / FN | Trial TP / FP / FN |
|---|---:|---:|---:|
| Profiles | 33 | 29 / 2 / 4 | 33 / 0 / 0 |
| Rules | 58 | 53 / 8 / 5 | 58 / 7 / 0 |
| Entries | 48 | 45 / 2 / 3 | 48 / 2 / 0 |
| Total | 139 | 127 / 12 / 12 | 139 / 9 / 0 |

Precision rose from 91.37% to **93.92%** and recall from 91.37% to **100%**. The independent ≥95% precision requirement failed. This is a paired heading projection. Including existing nonheading ancestry adds one already available 4F witness on p. 22 (128/139 discoverable, 11 additional). Do not claim twelve new source discoveries.

The embedded set contains eight starts in five items. Six occur as paired titles on pp. 195, 263 and 317, one opens flattened prose on p. 86 and one opens a table on p. 232. The control missed eight and offered three fused titles. The trial recovered 8/8 without false splits in that subset. Four further standalone labels were recovered on pp. 5, 8, 22 and 222. Nine inherited caption false starts remain on pp. 5 (two), 8, 12, 22, 85, 86 and 196 (two). Keep them in scoring. Same-name captions on pp. 5 and 12 cannot be deduplicated solely by string.

## Failure at the consumer boundary

[All 110 trial scope assignments](scope-4g.csv) retain the prior parent and subject for comparison. The PDF reviewer ended Giant Fly before Golden Lions on p. 222. The next displayed heading came too late. One silent carryover affected **12 fragments** from text 6410 through 6420 including both spans of 6412. Three correct 4C controls (6410, 6413, 6417) would regress even while 6408 gains the missing profile. Opening a nested profile must leave the enclosing entry available to resume. A caption or a returning paragraph can also interrupt a record. Avoid applying these assignments.

The export digest, native serialized object before/after, original 14,836 fragments, full 4E candidate map, 4F paths and all 182 joins, 185 supports, nine returns and ten interruptions matched. All new title slices round-tripped against source text or the native table cell. No 4F join straddled different trial scopes. These checks establish preservation of original evidence, not correct projected scope.

## Performance and disposition

Five alternating fresh processes per arm, seven warm iterations per process after first use, same workstation and cached features. Cold includes startup, 4F preparation and detector. Warm isolates title discovery and scope projection over the full book. Nearest-rank p95 for cold is the maximum of five. [Raw measurements](performance-4g.csv).

| Arm | Cold p50 / p95 seconds | Warm p50 / p95 ms | Median peak MiB | Compact full view bytes |
|---|---:|---:|---:|---:|
| Heading control | 1.976 / 2.016 | 7.07 / 10.42 | 318.2 | 124,858 |
| Trial | 2.320 / 2.356 | 53.72 / 59.39 | 379.3 | 131,732 |

The independent sparse delta uses 7,099 bytes. Avoid a second materialized title index, unrestricted first-cell promotion and automatic propagation until the next heading. Preserve cached witnesses and rejected fixtures. No production deletion is warranted. Goal 4H should test termination and resumption against explicit inline returns and intact cross-page controls. Goal 4I owns caption discrimination. Requalify the combined gate before optimizing projection.
