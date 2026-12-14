# Rule representation decision

**Keep Buddy’s existing graph in production. Test stable assertion IDs in the next offline ingestion experiment.** Whole-book ingestion and execution remain on hold.

## Source contract

A durable entity identifies the subject. An assertion carries an independently citable claim with its conditions, quantities, units and scope. A relationship records direction, meaning and the evidence for that direction. A source occurrence identifies the edition, physical page and span or cell. A temporary change belongs to a scoped assertion and leaves the base entity intact.

## What the comparison established

The four reversible representations preserved the supplied records. Buddy needed an experimental encoding to round-trip the complete inventory. The test did not demonstrate native admission of that encoding. The three alternative layouts recovered no missing dependencies from identical proposals.

Independent reviewers found the required facts in 14 of 15 probes and complete directed paths in 2 of 15. This was fresh review of previously exposed material. A fact embedded in a qualified field can answer a question even when no explicit path exists. Keep field access and traversal as separate measures.

| Option | Decision |
|---|---|
| Existing Buddy graph | Retain in production. Revise the experimental mapping before normal admission. |
| Ordered entity properties | Retire positional references. Insertions move unrelated targets. |
| Assertion vertices | Defer until reuse or smaller updates justify additional joins. |
| Keyed assertions within entities | Use as the research reference. Stable targets and compact reads warrant testing scoped identity. |

## Aggregate results · 2026-12-14

### Preservation and reconstruction

All four reversible views preserved 5,579 gold records, 28,337 edge occurrences including evidence references, and 8,310 evidence entries. The Buddy adapter encoded nested values and preserved original relationship types alongside a fallback relation. Direct scalar mapping alone could not express 3,244 property bags. This experiment does not establish production admission.

The automatic replay preserved 2,266 proposals, 1,368 proposed relationships and 4,129 mechanics on 121 saved Terra pages. Only 753 mechanics had a unique same-line name match. Keep these owner candidates provisional. The earlier reviewed scores below apply once to the unchanged proposals across all four views. They cover subsets of the replay.

| Panel | Claims | Nodes | Required links | Complete dependency sets |
|---|---:|---:|---:|---:|
| Development | 331/336 | 191/198 | 121/831 | 10/194 |
| Prior confirmation | 27/40 | 59/64 | 34/253 | 4/61 |

Of the 710 development link misses, 672 required a target outside the local proposal set. On confirmation, 144 of 219 did. This makes document-wide identity resolution the next priority. See the [binding study](BINDING.md) for the distinction between finding a passage and admitting a link.

### Consumer evidence

All views preserved 646 trace checks across 41 saved fixtures. A separate status projection classified 40/41 correctly. The error involved simultaneous invalid and missing inputs. Retaining both and prioritizing known invalidity recovered the disposition in a post-freeze check. No execution was rerun.

Across 60 saved ranked packets, the views retained 203/205 evidence groups and 58/60 complete questions. Both missing groups were companion clauses. All 99 requested table rows were present. Only 71 matched a contiguous sequence of HTML header labels directly. The others required looking at ordinary cells, printed headings or multiple header levels. This measures availability after ranking. It does not prove correct interpretation of every cell or a live retrieval gain.

### Performance and cost

| Gold view | Serialized bytes | Index bytes | Build ms | Peak KiB | Cold p50 / p95 ms | Warm p50 / p95 ms |
|---|---:|---:|---:|---:|---:|---:|
| Buddy with reversible adapter | 16,032,929 | 421,289 | 140.89 | 162,234 | 72.46 / 73.88 | 0.734 / 1.832 |
| Ordered properties | 7,077,890 | 390,730 | 59.34 | 101,204 | 30.19 / 31.06 | 0.155 / 0.290 |
| Assertion vertices | 7,377,659 | 524,131 | 19.02 | 102,014 | 27.82 / 28.69 | 0.143 / 0.261 |
| Keyed assertions | 6,975,906 | 368,411 | 14.59 | 98,528 | 27.85 / 28.61 | 0.125 / 0.227 |

Local test on one pinned CPU with a 3 GiB address-space limit. Ten fresh processes per view. Cold includes parsing memory-resident data, indexing and the first two-hop request. Warm measures serialized two-hop reads over nine request groups repeated 12 times per process. Index size is a serialization estimate. These numbers exclude model startup, disk, database and network. The adapter includes extra validation and decoding. Avoiding deep copies also reduced ordered-property build time in a separate sensitivity check.

Inserting a property moved six positional addresses. Keyed assertions kept stable addresses, but a numerical edit rewrote 4,753 bytes against 370 for a separate assertion vertex. Defer eager splitting, duplicated evidence and cached projections until the workload justifies their maintenance cost.

All arms reused saved proposals. Zero new inference calls, uncached input, cached input or output tokens and $0 incremental provider cost. Historical extraction of the 16 scored pages used 208,005 uncached input, zero cached and 127,587 output tokens at an estimated $0.845940. Independent review time is separate.

## Next decision

Resolve typed identities across the document before admitting deferred references. Keep conflicting candidates pending. Compare direct field access, inverse lookup and explicit links against the same evidence. Check complete consumer packets, correct ownership, citations, latency and update cost before changing storage. Keep the source reader available when the graph is incomplete.
