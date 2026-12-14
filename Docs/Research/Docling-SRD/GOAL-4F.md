# Goal 4F · Does the heading tell us who owns a rule?

**2026-12-13 · No-go for Goal 5.** Keep the hybrid as a research control. The six disputed examples were all evaluation errors for local ownership. The wider blind panel still contains consequential wrong assignments. No graph, consumer or source packet changed.

[4E baseline](GOAL-4E.md) · [Anchor ledger](anchors-4f.csv) · [Relationship ledger](relations-4f.csv) · [First labels](first-4f.csv) · [Adjudicated counts](metrics-4f.csv) · [Performance](performance-4f.csv) · [Decision](../../Design/DECISION-Docling.md)

## Separate the questions

| Relationship | Direction and cardinality | Decision |
|---|---|---|
| CONTINUES | Later fragment to its unique earlier fragment, optional | Retain as a reference. Choose at most one predecessor or abstain. Audit pairs use reading order, earlier then later. |
| CHILD_OF | Fragment to zero or one immediate structural parent | Derive from the last active heading. A local heading cannot establish the entire enclosing path. |
| GOVERNED_BY | Fragment to the applicable subject | Derive from ancestors when supported. The experiment permits one or none. Shared rules may need multiple subjects and remain unqualified. |
| INTERRUPTS | Inset to interrupted passage | Diagnostic only. Several regions can interrupt one scope. A filled background alone is insufficient. |
| RESUMES | Returning passage to prior active context | Derive for proven returns. A new paragraph may resume a section without continuing the sentence. These need distinct tests. |
| SUPPORTS | Note or explanation to table, potentially many-to-many | Retain as a proposal only. The heading path alone cannot prove applicability. |

## Independent recheck of the six

One reviewer used only printed anchors and adjacent PDF pages. In all six the printed immediate heading was correct and the subject occurred higher in the saved ancestry. No new extraction was necessary for the local answer.

| Physical page | Passage | Immediate heading | Subject | Full-path observation |
|---|---|---|---|---|
| 360 | Hooves | Actions | Riding Horse | Exact |
| 360 | Sting | Actions | Scorpion | Exact |
| 260 | Rake | Actions | Awakened Shrub | Exact, including the outer group |
| 279 | Bite continuation | Actions | Death Dog | Repeated same-entity heading collapsed |
| 336–337 | Pack Tactics | Traits | Warrior Infantry | Missing Warriors above the local pair. The two local nodes agree across views. |
| 337 | Freeze | Traits | Water Elemental | Repeated same-entity heading collapsed |

The old immediate-as-owner score remains 0/6. Auditing the original paths gives 6/6 correct immediate parents and 6/6 subjects present. B recovered all six automatically. Exact printed ancestry is 3/6, or 5/6 after coalescing the two repeated entity titles. Do not add six implementation wins to the historical result. The previous 37/48 owner result becomes 43/48 only as a counterfactual relabeling of these six. Keep the remaining cases in the original ledger.

## Controlled comparison

Same saved SRD 5.2.1 Docling export, all 364 pages, 4E continuous index, 4C path candidates, typography and 4D validator. One candidate universe for all arms. The 4E candidate map matched exactly. Separate common diagnostic proposals cover interruption, return and possible note-to-table relationships. No PDF conversion, paid inference, semantic rule extraction, graph or Writer.

- A uses the immediate heading as its subject proxy. B skips recurrent heading roles on the existing path. The generic test requires occurrence under at least three different parents and a style in which fewer than half the titles are distinct. No dictionary of rule names. B can be wrong where a recurring title is itself a subject.
- C resolves roles and explicitly stores each parent/subject pair. D applies identical decisions, deriving ordinary links during lookup with eight path overrides. Their complete diagnostic outputs were identical, including flags, continuations and support links. Only C stored 14,836 extra rows.
- Restore the outer path only on a supported return, or attach an inset to a matching boxed heading. Exclude headings and tables as paragraph endpoints. Respect closing punctuation inside quotes. Prefer the prior split-host return when outer styles agree. Check for unresolved ancestry when views have no shared suffix. Keep both the original path and the proposed exception. Title references and adjacent note markers offer limited support evidence within six neighboring references.

### Development and demolition

On the disclosed 4E ledger A retrieved 56/72 original owner targets with four false links, B 62/72 with four and C/D 65/72 with two. Moving from the literal Legendary Actions target to its governing Mummy Lord lost one old match. The immediate heading remains available. The original 4E ownership labels mix these roles.

Repeated labels alone gave 60/72. Adding style concentration recovered two more under B. Endpoint filtering removed two table joins. Checking punctuation and split-host returns restored the missing pp. 7–8 join and removed the Hazards join. Broad restoration crossed unrelated tables and lists. Restricting that mechanism removed six speculative joins. A generic competitor vote changed no result and was removed after full equivalence. Return inheritance improved two owner matches. Adding table proposals cost about 7 ms per warm book scan in isolation. A broad panel pass produced 207 overrides including ordinary table cells. Restricting titles to heading evidence reduced the final count to eight, sacrificing one apparent development gain. Conflict abstention left development hits unchanged. Local ablate.log retains the intermediate costs.

Regression checks reproduced the historical 93 labeled full paths and the subsequent 59/72, 6/6 and 63/72 complete-path results without losses. Automatic 4D continuation coverage returned from 73 to 74 of 74 true links. All 22 independently confirmed additions from 4E remained and all three false additions were rejected. This does not certify every accepted link in the book.

## New blind panel

Two additional PDF-only reviewers sampled four anchors per page over 20 pages plus 101 pair judgments. Random.Random(406).sample(range(5,365),10) selected 220, 218, 207, 299, 159, 329, 62, 78, 24, 45. Challenge pages were 5, 37, 136, 268, 356, 17, 109, 166, 259, 346. Labels were withheld until the candidate was frozen. This is an exposed book and includes previously studied pages. No claim of cross-corpus transfer. Quotes were matched by physical page and native provenance ordinal. Three multi-item quotes were bound by their opening title or text. All expected paths and evidence stay local.

| Arm | Nearest heading | Governing subject | Full chain | Known ends | Silent subject mismatches |
|---|---:|---:|---:|---:|---:|
| A immediate | 75/80 | 41/80 | 68/80 | 66/80 | 39 |
| B ancestry | 75/80 | 65/80 | 68/80 | 66/80 | 15 |
| C explicit | 77/80 | 67/80 | 70/80 | 68/80 | 13 |
| D hybrid | 77/80 | 67/80 | 70/80 | 68/80 | 13 |

D gained 26 subject matches over A without losing a correct blind subject. Distinct known ends were 67/79 for D and 65/79 for A. The boundary test requires the right leaf and the first outside heading. Some reviewers named a child opening as an end, including Actions inside Animated Object. Preserve those first labels as disagreements. All three reviewer-marked ambiguities remained unflagged. No arm abstained at any of the 80 anchors. Across the book D abstained on 42 nonempty paths and flagged 467 references versus 36 and 461 for the common control. The alerts do not establish silent error recall.

A fourth PDF-only reviewer rechecked all 66 continuity contrasts in shuffled order, without the earlier labels or model results. Initial labels included same-record or same-section transitions as paragraph joins. Retain 14/45 recovered first labels. The strict same-paragraph or split-field review reclassified 30 pairs. No predictions changed. All arms reached 14/14 precision and 14/15 recall, with 51 genuine breaks left separate. The pp. 109–110 uppercase continuation was offered but declined. Absence of a proposed negative is not a validated decision.

Discovery precision on annotated opportunities was 187/217 and recall was 187/203 (92.1%). Count the parent and entity independently per anchor. This is not book-wide precision. Of 16 undiscovered positives, one was a parent, three were subjects, six supports, five returns and one interruption. C/D recovered 5/13 supports and rejected or omitted all seven unrelated pairs. A/B recovered no supports. All arms recovered 3/9 returns and 3/6 interruptions. Two support links, one return and two interruptions reached validation but were declined. Fewer offers for unrelated notes may inflate precision.

## Failure ledger and next decision

Of 13 silent subject disagreements, ten subjects were available among candidates and three were absent. Some reflect specificity choices, such as Druid Spell List versus a level-specific list on p. 45. At least one is plainly consequential. On p. 345 the Blood Hawk record starts inside native code item 12605. On p. 346 text 12609 sits under Traits inherited from Black Bear. The correct nearest heading obscures a wrong entity. Other absent subjects include a merged Spy title on p. 329 and a displaced table on p. 24. No amount of skipping repeated headings repairs a missing subject boundary.

**Next experiment.** Freeze ownership logic. At transitions into mixed-format items, test whether existing provenance, typography and surrounding title patterns identify an unrepresented record start. Compare an explicit abstention against continuing the old subject. Include true continuations as hard negatives. Require a fresh PDF panel before enabling inheritance. Keep the execution and semantic graph projects separate.

## Performance and gates

Three fresh processes per arm, warm median and nearest-rank p95 over 11 repetitions. Cold includes import, loading saved evidence, reference indexing, common proposals, role construction and a lookup sweep. OS cache was not flushed. Warm scan below includes the repeated 4E traversal plus arm work and lookup, with shared inputs, role statistics and extra proposal sets already resident. The linked performance CSV separates warm arm build plus lookup from the lookup alone.

| Arm | Cold p50/p95 s | Warm scan p50/p95 ms | Lookup sweep p50 ms | Peak MiB | Incremental serialized bytes |
|---|---:|---:|---:|---:|---:|
| A | 1.846 / 2.128 | 33.8 / 44.6 | 1.70 | 319.5 | 7,868 |
| B | 1.818 / 1.904 | 35.1 / 39.1 | 2.45 | 319.3 | 7,868 |
| C | 1.851 / 1.875 | 45.1 / 51.4 | 1.54 | 318.8 | 798,307 |
| D | 1.852 / 2.115 | 44.3 / 48.4 | 2.55 | 318.4 | 14,922 |

D scans about 8,220 pages/s warm. The shared reference and proposal arrays encode to 3,077,959 bytes, excluding the source and feature cache. They contain 40,302 ancestry pairs, 14,438 continuity pairs, 514 interruption, 386 return and 2,499 support opportunities. D adds 182 continuation links, 185 proposed supports, nine returns and ten interruptions plus exceptions and uncertainty. C wins repeated lookup by about 1 ms per sweep but costs 783,385 more bytes. D takes about 10.5 ms longer than A per warm scan. Keep the richer representation experimental. No runtime dependency or continuous processing branch was added.

All 14,836 physical spans, native serialization, source hashes and original packet/citation hashes verified. Discovery, continuity recall, nearest heading, ownership, full ancestry, boundaries and silent error gates failed. No production rollout. Local evidence under Projects/.codex/rules-cite-edge-admission/scratch/goal4f includes protocol.md, lock.md, baseline.sha256, frozen.sha256, audit.sha256, SHA256SUMS, regression.log, warm.log and the primary and rechecked inventories.
