# Goal 2J · What survives deterministic graph construction?

**2026-12-14 · Ingestion failed. Retrieval failed its preservation gate. Execution remains unassessed.** Retain the citation graph for research. Hold automatic rule admission, production and expansion. [Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/72dbec0b6c563fb081c29d850e78bf8bcd116852/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#goal-2j--construct-a-graph-from-the-333-saved-terra-proposals) · [Prior Terra study](RELATIONSHIPS.md)

## Ingestion

The same 333 development proposals on 22 pages went into every view. No edited packets, prior pilot graph, questions, keys, character facts or source text beyond the cited excerpts supplied claims. No additional inference, embeddings, Writer or conversion. Provider spend was $0.

Three independent reviewers each inventoried 111 proposals and their excerpts before scoring. Their 1,202 semicolon-delimited claim units are a working denominator. Granularity varies, each record had one reviewer and source omissions were recorded separately. These counts describe the available proposal content. They cannot measure whole-book recall.

| View | Nodes | Edges | Median construction |
|---|---:|---:|---:|
| Source citations | 3,068 | 3,036 | 9.07 ms to construct evidence records |
| Sentence and expression candidates | 4,247 | 4,525 | 18.66 ms |
| Heading and mention candidates | 4,344 | 4,874 | 49.05 ms including canonical serialization round trip |

Local Python, eleven builds per view. Work differs across views. Peak verification process RSS was about 61 MiB. The final three verbatim links bring the total to 4,877 edges. Most edges express provenance and decomposition. They do not represent independent game rules.

- All 333 records retained the original statement, uncertainty and source addresses. The 1,518 citations resolve to 1,378 distinct spans at 1,357 source locations. Buddy evidence references preserve line, cell and offset details. Repeated occurrences remain separate.
- Deterministic English clause patterns proposed 275 directed expressions from 516 sentence segments. Of 333 records, 113 had no parsed expression, accounting for 385 reviewed units. Even if every proposed expression recovered one distinct unit, that would cover at most 22.9% under this representation. A compound sentence can preserve several more facts as text.
- The strict check required a single complete statement, an exact unique quote, a parsed expression and no recorded uncertainty. Three local statements qualified for verbatim links. All three matched reviewed claims. No automatic cross-record semantic binding qualified. Precision for such bindings is undefined. The 95% relationship recall gate failed. This rejects this parser and admission strategy. It does not establish a ceiling for deterministic methods.
- Heading comparisons used Buddy label normalization. There were 89 unresolved possessive mentions and 59 possible heading matches. Names alone never authorized a join. The deck's Sage card and the Sage background illustrate the hazard.
- Reversing construction order preserved the graph. Sixteen tests across four pages duplicated records, withdrew support, removed headings or altered scope. Cached record reconstruction with global relinking matched clean reconstruction in every case and preserved unrelated record content. This tests stored proposals, not incremental PDF conversion.

### Direct inspection before search

| Probe | Present in the saved evidence | Missing in the graph |
|---|---|---|
| Avatar of Death | Initial trigger, a separate ally trigger, per-draw limit and summoner-dependent formulas | An event-specific link between the drawer and initial summoner. The first trigger never became a typed relationship. |
| Mira | The Sage grant, the feat's choice and cost, and the class preparation rules | A validated grant from the background to the qualified feat and two distinct paths to eligibility. The background statement alone carried six reviewed units. |
| Sleep | Selection, two saves and termination coexist in one proposal | That proposal had six reviewed units. The parser identified only the ending clause as a candidate. The immunity statement had no typed expression. |

## Retrieval

Search used a local SQLite FTS5 index over the same proposal text, uncertainty and quoted evidence. Each query had identical top 32 lexical seeds and four proposal slots. Each top-four seed contributed 35% of its lexical score to neighbors once, using shared physical source locations, then shared cited subjects and heading references. Unresolved names never conferred authority. No per-question tuning. This isolated comparison differs from 2I's full-source reader.

| View | Target excerpt | Evidence sufficient | Evidence tokens p50 / p95 | Cold ms p50 / p95 | Warm ms p50 / p95 |
|---|---:|---:|---:|---:|---:|
| Flat | 61/72 | 63/72 | 437.5 / 674 | 14.73 / 15.56 | 0.059 / 0.108 |
| Shared location | 65/72 | Same quote count as final | 449 / 674 | 14.71 / 15.35 | 0.060 / 0.108 |
| Typed subjects | 65/72 | No separate review | 449 / 674 | 14.78 / 16.46 | 0.061 / 0.109 |
| Heading references | 65/72 | 67/72 | 449 / 674 | 14.65 / 15.68 | 0.061 / 0.109 |

Cold measures file loading, shared graph setup, indexing and first search in 24 fresh processes per arm after imports. All arms load the same harness. Warm measures 720 searches per arm. Token counts use o200k_base over returned text including quotes. This is local research latency on 333 proposals. It excludes Writer, network and runtime evaluation.

The shared-location view already achieved the final exact-quote gain. Typed and linked views produced identical ordered packets to the location view. Of 72 targets, 70 appeared in cited excerpts, 69 reached the seed set and 65 reached the final packet. Conditional target coverage was 65/70. The two absent targets were headings. A heading miss can still leave sufficient substantive evidence.

Three independent reviewers judged 126 distinct question/packet combinations without arm labels using only the four supplied records per combination. Each reviewer covered one family. Sufficiency measures whether a reader could answer from the excerpts, not verified rule selection. No packet included a target certified by the strict verbatim gate.

- **Seven gains** covered the ally trigger's source context, choice of spell targets, spell classes, range, center, school and the condition remaining after unconsciousness.
- **Two regressions** displaced material components and the cost of voluntarily ending concentration. Related passages can crowd out the necessary evidence.
- **Three shared misses** concerned starting recommendations, initial spellbook count and the deadline for holding a readied spell.

The paired gain was 4/72. A descriptive 95% bootstrap interval over 16 target pages spans −4.0 to +10.8 percentage points across 5,000 draws. This development sample cannot establish generalization. The loss of two previously supported premises independently fails retrieval.

## Execution

A format-only adapter presented the sealed graph to the existing local harness without retrieval or authored semantic edges. Four character variants lacked a compiled preparation rule. One lacked a caller class and stopped at preflight. Six encounter variants lacked an owned spell node. Five event variants had no operation in the harness. **0/16 assessable**, no state patches. None of these outcomes scores a correct ruling. The separate protected replay reproduced 12 character, 23 map and six compiled results exactly against its original graph.

## Decision

Keep the flat control and shared-location links. Reject unconditional neighbor boosting as a default. First test preserving a unique premise when admitting a related passage. For construction, isolate one question on the saved claims before considering another extraction pass. Can the representation preserve multiple conditions and consequences from one proposal without guessing who fills its roles? Keep those studies separate.

Input receipt manifest SHA-256 `3bd7d399b05f4a68b2e3cda811d7a2d6487f1b9daa193c53817c595e8753ee07`. Candidate manifest SHA-256 `7c1d90bb027be787d12aba14d962128d71d1c72e7448fcf2542a68ba3dcfbf73`. Review effort included three inventory assignments and three packet reviews. Individual reviewer minutes were unavailable. Retain the graph, ledgers, packets and keys locally.
