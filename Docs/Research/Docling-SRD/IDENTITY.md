# Goal 2A–2F · Resolving identities across a rulebook

**2026-12-14 · Reject automatic binding. Hold dependency discovery.** Indexing made repeated lookups cheap. The independent inventory exposed a more fundamental problem. When a local destination was missing, a different destination could look unique.

## First-pass decisions

| Measurement | Buddy development | Registry development | Buddy blind | Frozen registry blind |
|---|---:|---:|---:|---:|
| Intended target in candidate pool | 183/220 | 220/220 | 8/27 | 14/27 |
| Correct physical destination | 121/220 | 220/220 | 5/27 | 12/27 |
| Correct among issued destinations | 121/123 | 220/220 | 5/7 | 12/23 |
| Wrong destinations issued | 2 | 0 | 2 | 11 |
| Preserved ambiguity | 12/12 | 12/12 | 1/3 | 1/3 |
| Correctly pending after withdrawal | 5/6 | 5/6 | 1/3 | 1/3 |
| Kept distinct | 2/8 | 8/8 | 0/3 | 1/3 |
| All decisions including intake failures | 140/246 | 245/246 | 7/36 | 15/36 |

Blind registry recall was **44.4%** (Wilson 95% interval 27.6–62.7%), precision **52.2%** (33.0–70.8%), candidate recall 51.9% (34.0–69.3%) and ambiguity preservation 33.3% (6.1–79.2%). Buddy recall was 18.5% (8.2–36.7%) and precision 71.4% (35.9–91.8%). Small, clustered samples make these descriptive. Even development's 220/220 gives a lower bound of 98.3%. Required precision ≥99%, recall and preserved ambiguity ≥95%, zero consequential merges and zero protected losses. No correct control decision was lost on either panel, yet the registry turned abstentions into errors. No production writes or downstream behavior reruns.

## 2A · What counted

Freeze the existing gold, 364-page SRD 5.2.1 Docling export, continuous index, structural control, 121-page Terra pilot, earlier binding and dependency work, [keyed assertions](REPRESENTATIONS.md), failure records and protected fixtures. The manifest covers 6,029 files. Gold supplies evaluation labels only. Use observed wording, physical site, request kind and column where supplied. Both arms see the same possible destinations. Score the exact destination occurrence within this revision. A broader entity earns no credit for a requested assertion. A correctly located assertion says nothing about whether a relationship follows from it.

Of 220 positive development requests, 173 were references (108 property/mastery, 43 list, 18 prose, four abbreviation), 21 governing owners including eight across pages, ten scoped assertions and 16 same-site case variants. Include 12 ambiguous requests, six simulated withdrawals and eight distinct pairs. The negatives test separation, while the same-site probes are weak evidence of cross-occurrence equivalence. All positive development targets had registry entries by construction.

| Positive subset (overlapping) | Buddy | Registry |
|---|---:|---:|
| Column or list | 104/151 | 151/151 |
| Prose references | 6/18 | 18/18 |
| Without dominant table page | 58/112 | 112/112 |
| Unique positive requests | 68/129 | 129/129 |
| Local extraction witness | 15/45 | 45/45 |
| Pilot page without linked witness | 2/6 | 6/6 |
| Outside pilot, source only | 104/169 | 169/169 |

A witness means shared local evidence or normalized proposal label on the page. It does not certify semantic extraction. Withholding an entry tests missing information artificially. It cannot establish absence from the original book.

## 2B · Existing Buddy control

Run `resolve_identity_against_context` with neutral same-kind concept objects, no seeded bindings, aliases or redirects. Use native `dedup_nodes` for pair probes. This measures a World lookup adapted to document addresses. Unnamed owner queries have no equivalent World operation and stay pending. Of 99 missed positives, 37 failed discovery including 21 owners and 62 remained ambiguous after discovery. The separate source-local protection found 183 candidates and bound zero existing identities without review. Keep that protection.

Buddy's normalization, type checks, reviewed bindings, alias and redirect history and predicate validation remain useful. The graph-memory similarity diagnostic combines compatible class (0.15), label similarity (0.55) and anchor support (0.4), caps mismatched classes at 0.45 and recognizes matching corpus references. Greedy assignment defaults to 0.6. That diagnostic did not select World destinations. Unscoped consolidation by normalized name and class produced 2,320 duplicate keys across the book and six false merges in eight distinct probes. Counting duplicate keys cannot establish the number of duplicate real entities.

## 2C · Experimental registry

Keep parallel extraction independent of lookup. A document-local occurrence has an original label, proposed kind, structural ancestry, provisional owner, physical pointer, possible aliases and proposal keys. Separate the canonical candidate from owner-specific implementations, scoped changes and keyed assertions with their own supporting occurrences. Preserve all alternatives, disagreements and pending references. Names point to sets. An occurrence key remains stable while its source anchor is stable. Equivalence across revisions or across two differently worded implementations remains unproven.

The index offers 3,143 headings and 2,479 provisional record or clause starts, including 1,619 total addresses with possible pilot witnesses. The sidecar retained 6,395 proposal payloads, 16,325 links and 4,526/4,526 evidence records by exact reconstruction. All 14,836 source fragments remain available. Preservation does not guarantee a searchable key for every cell, condition or exception. No protected input changed.

## 2D · One change at a time

Each row compares all 246 decisions with its parent. Found and correct use 220 positive requests. Wrong counts all issued errors. Build excludes materialization. Peak includes loading the full experimental sidecar.

| Arm | Parent | Found | Correct | Wrong | All correct | Gains / losses | Build ms | Peak KiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| a0 | Buddy | 167 | 113 | 2 | 132 | 0 / 8 | 2.7534 | 106908 |
| a1 | a0 | 183 | 121 | 2 | 140 | 8 / 0 | 12.1164 | 106864 |
| a2 | a1 | 183 | 167 | 2 | 186 | 46 / 0 | 12.152 | 106820 |
| a3 | a2 | 199 | 178 | 0 | 197 | 11 / 0 | 20.0466 | 105980 |
| a4 | a3 | 199 | 190 | 0 | 215 | 18 / 0 | 20.079 | 106348 |
| a5 | a4 | 199 | 196 | 0 | 221 | 6 / 0 | 20.1239 | 106644 |
| a6 | a5 | 199 | 197 | 0 | 222 | 1 / 0 | 19.9 | 106596 |
| a7 | a6 | 219 | 210 | 8 | 235 | 13 / 0 | 19.749 | 106564 |
| a8 | a7 | 219 | 214 | 4 | 239 | 6 / 2 | 20.1281 | 106880 |
| a9 | a8 | 220 | 214 | 4 | 239 | 1 / 1 | 20.0343 | 106864 |
| b1 | a7 | 219 | 216 | 2 | 241 | 6 / 0 | 20.0059 | 106388 |
| b2 | b1 | 220 | 216 | 2 | 241 | 1 / 1 | 19.6376 | 107080 |
| b3 | b2 | 220 | 217 | 1 | 242 | 1 / 0 | 20.1726 | 106820 |
| b4 | b3 | 220 | 218 | 0 | 243 | 1 / 0 | 20.0474 | 106272 |
| b5 | b4 | 220 | 220 | 0 | 245 | 2 / 0 | 19.8679 | 106608 |

- a0–a3 tested literal labels, Buddy normalization, column tokens in ancestry and aliases from qualifiers or witnessed initials. Keep normalization and columns for candidate discovery. The 46-decision column gain is concentrated in repeated structures. Aliases can erase distinctions.
- a4–a6 used local scope, structural kind and outer definition preference for columns. Scope fixed six false pair merges and eight unresolved same-site probes. Structural kind is a proxy for meaning.
- a7 tried the closest ancestor and issued eight wrong choices. a8 skipped headings occurring more than twice and lost two correct decisions. a9 added a nested record scan and traded one gain for one loss. Reject as standalone policies.
- b1 branched from a7 and skipped headings occurring at least 1% as often as the total heading count. b2 added a 32-fragment nested scan. b3 stopped carryover at sentence-leading clauses. b4 resumed parent context after a table. b5 preferred English definition leads. Freeze b5 for review only. Frequency, lookback and English syntax introduce maintenance costs and cannot establish ownership.

Saved MPNet vectors ranked 14/18 aligned contested development targets correctly at a3 and 24/29 at b5, with four wrong and one tie at b5. Ranking cost another 21,627,008 bytes of vectors. Keep it diagnostic. Thirteen remaining ambiguous b5 results lacked disambiguating context, including a withdrawn target. Four earlier Terra choices concerned different requests. No justified matched adjudication experiment remained. Terra's ability to resolve these cases is unmeasured. Writer stayed off. New uncached input, cached input, output and provider charges were all zero.

## 2E · Reconstruction and performance

All nine projected edits matched a fresh reverse-order reconstruction with zero unrelated changes. Introduce a later definition, rename, add an alias, create a conflict, repeat an ability under another owner, correct ownership, supersede an assertion, withdraw support and settle a pending request. Reverse invalidation revisited 3–15 of 155–156 unique requests. Single observations ranged from 0.036–0.367 ms versus 21.3–37.4 ms for reconstruction. This assumes stable anchors and a supplied delta. Re-pagination, concurrent publication and arbitrary ordinal shifts remain open.

| Local measurement in ms, p50 / p95 | Buddy | Registry |
|---|---:|---:|
| Development load + build | 9.67 / 10.28 | 32.79 / 33.85 |
| Development cold through first lookup | 13.54 / 14.18 | 32.83 / 33.89 |
| Development warm lookup | 3.793 / 3.974 | 0.0022 / 0.0076 |
| Development deduplicated batch | 480.75 / 485.86 | 0.543 / 0.564 |
| Blind cold through first lookup | 9.68 / 10.68 | 33.05 / 35.43 |
| Blind warm lookup | 3.783 / 4.075 | 0.0043 / 0.1296 |

Ten randomized fresh processes per arm per panel, one logical CPU and 3 GiB address-space limit locally. Cold starts at reading projected records after imports. The first blind request lacks a name, so Buddy immediately abstains. Warm includes the request mix without answer caching. No PDF work, database, network or production latency included. Median development peak was 58,646 versus 65,176 KiB. Serialized World objects were 686,213 bytes. Registry rows were 2,335,113 bytes plus 356,136 bytes of postings. The separate preservation sidecar was 12,645,952 bytes. Avoid loading the sidecar per request. Index-only builds at 91/182/273/364 pages took 3.5/7.1/11.7/18.3 ms for 1,070/2,103/3,497/5,622 records. Retain batched lookups and use reverse invalidation only for repeated work.

## 2F · Independent qualification

After freezing b5, three independent reviewers inventoried PDF pages 63–65, 235–237 and 313–315 without outputs, previous findings or keys. Map their inventories to physical destinations before scoring. This is independent review of previously processed source. It provides no unseen-book qualification. Two distinctness pairs lacked separately keyed cells and failed at intake for both arms. The 34 runnable requests include all 27 positives. One withheld row was already unindexed, making that pending test weak.

| Positive request | Buddy | Registry |
|---|---:|---:|
| Governing owner | 0/12 | 5/12 |
| Reference | 4/9 | 4/9 |
| Scoped assertion | 0/3 | 2/3 |
| Same identity | 1/3 | 1/3 |
| Linked extraction witness | 5/19 | 12/19 |
| Pilot page without linked witness | 0/8 | 0/8 |

**First loss among the 15 missed positive requests**

1. **Seven lacked an indexed destination.** Four required table entries, two requested a colon-delimited option and one needed a nested effect. The PDF fragments existed. Several relevant labels also appear in saved proposals.
2. **Six had an address outside the candidate pool.** Local governing clauses and nested options fell outside the ancestor search. Two cases picked a species heading instead of the stat-block heading. Even crediting both would yield only 14/27 recall and 14/23 precision.
3. **Two stayed tied.** A repeated action and a repeated creature name remained ambiguous.

Nine wrong positive bindings plus two unsupported negative bindings account for the 11 errors. A local option was linked to a remote general definition. Removing a class feature exposed a multiclass rule with the same label. A bare term selected a particular item option. Seven of twelve owner answers were wrong. The single runnable distinct pair stayed separate. Two of three same-identity requests failed to reunite, both through abstention. These probes cannot certify zero harmful merges or count all duplicate semantic entities. No retuning followed scoring.

## Decision and next experiment

Buddy can supply normalization, safe admission and evidence history. The current resolver cannot supply safe document-wide identity. Keep occurrence, implementation, assertion, owner and contextual modification distinct. Saved evidence can yield deterministic addresses and cheap repairs. Deciding whether two occurrences express the same rule, grant a separate right or change another assertion may require semantic interpretation.

**2G · Measure addressability before ranking.** First project existing proposal subclaims and native table coordinates with headers, governing notes, owner alternatives and physical spans. Measure whether the correct destination is representable with perfect selection. Then change candidate generation alone and measure availability in the pool. Finally test abstention when scope evidence is missing or rivals are hidden. Retain both frozen controls and charge every abstention against recall. Distinguish occurrence precision from independently reviewed semantic equivalence. Require fresh blind confirmation including withheld targets, pairs, cross-page owners and alternative acquisitions. Keep the same quality gates. Revisit model extraction only for demonstrated missing evidence. Hold Goal 3.

Input manifest SHA-256 `6a3d5cf79b0147c8f1031c888ec3f9e2ea117cedb33bcf79862a0f042fbd544f`. Pre-review seal `a2e050a87103d3c98d70c7852799f3e7dc80b48049dd29905bc481fa1d9cc674`. Both arms reproduced every saved decision. Individual judgments, source packets and reviewer annotations remain local.
