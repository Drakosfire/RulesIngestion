# 2H · Which role does a rule passage serve?

**2026-12-14 · Reject automatic admission. Keep dependency discovery held.** A passage search can help a reader even when a system cannot identify the governing rule. On 108 fresh questions, 83 packets included the required support. Only 33 had the right role, first citation and support together. None of the three disclosed consumers could independently establish its state-dependent conclusion.

[2G control](ADDRESSABILITY.md) · [Arm results and timings](2H-arms.csv) · [Role and layout breakdowns](2H-segments.csv) · [Decision protocol](https://github.com/Drakosfire/DungeonOverMind/blob/9b5163a3cc06fa0dcb6c5870c9858a869eacf832/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#goal-2h--derive-rule-roles-from-saved-evidence)

## Independent qualification

Freeze before selecting material. Three fresh reviewers saw only their PDF pages and inventory instructions. Their 108 distinct natural questions covered 106 target occurrences on five assigned windows (28–33, 197–202, 238–243, 269–274 and 288–293). The review included class grants, nested effects, tables and embedded creatures. These were newly reviewed regions of a previously indexed book. There were 18 additional negative controls. Map physical anchors before scoring. Two visually tabular anchors appeared as individual native text rows. Preserve layout counts by native representation. Do not count an unseen-book test.

| Frozen scoped reader with saved annotations | Result | 95% Wilson interval |
|---|---:|---:|
| Addressable occurrence | 108/108 | 96.6–100% |
| Discovered in pool | 101/108 | 87.2–96.8% |
| Requested role inferred | 63/108 | 48.9–67.2% |
| Exact first choice | 58/108 | 44.3–62.8% |
| Supporting quote among four passages | 83/108 | 68.1–83.8% |
| Correct role and exact supported choice | 33/108 | 22.7–39.8% |

Seven anchors were never discovered, 18 ranked below the packet, 25 appeared only as secondary support, and 25 exact first choices had the wrong role. The 33 joint hits measure localization. They do not certify a complete semantic interpretation. Every positive received a choice. Including twelve wrong admissions on ambiguity and withdrawal probes gives 58/120 exact choices among all issued destinations. The required precision is 99%. No abstention earns positive recall.

| Slice | Questions | Found | First | Support | Joint |
|---|---:|---:|---:|---:|---:|
| Entity | 18 | 16 | 5 | 12 | 0 |
| Implementation | 34 | 33 | 22 | 29 | 5 |
| Assertion | 36 | 33 | 18 | 27 | 15 |
| Occurrence | 20 | 19 | 13 | 15 | 13 |
| Text | 100 | 95 | 56 | 81 | 31 |
| Native cell | 8 | 6 | 2 | 2 | 2 |
| One per distinct target | 106 | 99 | 58 | 81 | 33 |
| Excluding largest table | 106 | 99 | 57 | 82 | 32 |
| Targets seen once | 104 | 98 | 57 | 80 | 32 |

The scoped arm returned an answer on every ambiguous label and every removed destination. It separated all six pairs with supplied physical locations. The pairs test address separation only. The 2G name resolver preserved 6/6 ambiguous and 4/6 pending controls. A separate margin filter preserved 6/6 ambiguous but accepted five replacements and called the last ambiguous. Withdrawals exclude the selected occurrence from the choices. They do not erase every copy of a statement. A false binding here means that the resolver issued a destination when the control required deferral.

**Do role requests help?** Over identical 2G pools, the original neutral lookup picked 11/108, caller roles 15/108 and inferred roles 15/108. Only 17 targets were reachable. The supplied role inflates joint success by design. The largest improvement came from searching actual passages. A single first-ranked passage gave 59 exact hits after role ranking. Four passages contained 78 supports with the same 59 exact hits. Returning more evidence does not identify which claim governs.

**What should we keep?** The development winner failed to generalize. The simpler term-coverage arm with saved annotations found 106/108, picked 73/108 and included 93/108 supports with 45 joint hits. It too bound all twelve negatives. Retain it as a search control only. On 41 matched pilot targets, adding saved labels to scoped search moved first choices from 23 to 24 and support from 33 to 34. For term coverage, the same comparison moved first choices from 28 to 30 and support from 32 to 35. These are small paired samples. Do not switch models on this evidence.

## What changed in development

Three independent PDF reviewers supplied 24 natural questions per probe, ten entity requests, 21 implementation requests, 30 assertions and 11 locations. Only the question goes to retrieval. One diagnostic also gets the requested role. A common adapter extracts a capitalized phrase for the legacy APIs. These results measure that adapter and the lookup together. The original structured replays are separate.

| 72 questions | In pool | Exact first choice | Support in packet | Role + exact + support |
|---|---:|---:|---:|---:|
| Buddy lookup | 13 | 11 | 11 | 6 |
| 2F | 13 | 11 | 11 | 6 |
| 2G | 14 | 2 | 2 | 2 |
| Same 2G pool, caller role | 14 | 14 | 14 | 14 |
| Same 2G pool, inferred role | 14 | 13 | 13 | 7 |
| Native full-text, first hit | 45 | 23 | 23 | 12 |
| Role ranking and four passages | 45 | 23 | 37 | 11 |
| Scoped source search | 65 | 34 | 50 | 17 |
| Scoped search with saved proposals | 66 | 37 | 55 | 19 |

The first comparison keeps the candidate lists identical. The role-informed arms also rerank by term overlap. Their gain over the original includes that change. Comparing caller and inferred directly isolates the role signal. The caller supplies an upper-bound diagnostic only. English question cues matched the reviewed role 41/72. An explicit role cannot recover absent candidates.

The broader experimental reader used SQLite FTS5, native spans, table rectangles, headings and claim boundaries. It kept up to 32 candidates. We tested phrase search, a table title carried into nearby content, term coverage, a margin guard, then scoped expansion from observed headings. Native order replaced lexical sorting of source pointers before freezing. Keep the smallest source view for diagnosis. A broader packet can cover the right passage while its first choice remains wrong. Reject automatic promotion of a field, derived name or table mention. No need to persist every inferred role as a graph node.

The 364-page source has 14,836 physical fragments. Index 23,826 nonempty text or cell addresses. Leave 322 pictures and six empty table fragments in source. All native pointers and values remain available. The 121-page Terra arm adds names only where a saved evidence line matches the normalized source on the same pilot page (4,015 addresses). The arms share all other data. This measures the value of those annotations, not a new extraction pass. Eleven off-pilot matches were excluded. Across 35 pilot-target questions the scoped arms localized 14 vs 17 first choices and 24 vs 28 supporting passages. Cross-check the matched slices in the segment file. Indexing additional pages may change ranking outside the pilot.

## Consumer challenge

The caller supplied sheet, grid, actor and event facts to one read-only harness. No expected roles or gold links entered construction. A bounded expansion used literal source introductions and nearby records. It extracted conditions, fields, and a limited grammar for halves and rounding. It could expose evidence but could not validate a complete action. The adapter never authorizes a state patch. Returning a pending result cannot establish correct invalidity or a GM decision.

| Probe | What the packet contained | Failure under changed inputs |
|---|---|---|
| Mira | Spell description, class preparation material, background and feat evidence. 135 occurrences, 1,655 evidence tokens. | Removing either grant, emptying the spellbook or omitting class did not produce distinct eligibility or resource decisions. |
| Sleep | Spell metadata, effect and immunity passages. 57 occurrences, 1,165 tokens. | Changing the wall, click, slot, caster or roll left the output unchanged. No supported footprint, timing or termination decision followed. The supplied grid policy is a runtime input. |
| Avatar | Card, embedded statistics, languages, inherited proficiency and attack count. 57 occurrences, 1,173 tokens. | The text exposed two half-value expressions and different rounding policies. The system could not associate the acting character with the summoner or separate participation by draw. |

None of the three passed. The Avatar's default rounding clause occurs twice. The reader kept both equivalent witnesses. With a caller-provided summoner and aligned field names, arithmetic gave 23 HP and two attacks versus 36 HP and three. That bypassed the unresolved actor binding. It also returned the same arithmetic after a repeated trigger. Give no reconstruction credit. Later stat changes, ambiguous placement and inherited termination conditions remain open. Removing a selected occurrence or condition suppressed that evidence. The harness could still propose other passages. The original 41 protected outputs independently replayed exactly, which validates preservation only.

## Old inputs and regressions

Replay the 282 development and 134 previous qualification decisions through their original interfaces. Buddy, 2F and 2G reproduced their stored choices. The old requests carry a task and locator instead of natural questions. A title preference over existing admitted 2G choices is a diagnostic, not an inferred human role.

| Historical decisions correct | Buddy | 2F | 2G | Title preference |
|---|---:|---:|---:|---:|
| Development / 282 | 147 | 260 | 278 | 273 |
| Previous review / 134 | 36 | 96 | 107 | 110 |

Of 16 prior wrong bindings, four were missing exact addresses, four failed discovery, five failed selection and three were unsupported substitutions after withdrawal. Four of five selection errors changed to correct governing headings. The remaining selection error, missing addresses, wrong pool and withdrawn substitutions persisted. A new table substitution cost one previously correct decision. Development lost two embedded entity choices, a qualified owner, a continuation and a local definition. Reject that preference. Preserve the exact-span ledger and score alternate anchors separately. Body-versus-title ambiguity and a fused creature boundary still require different repairs.

Nine original reverse-index changes matched reconstruction. A second test updated projected records in the scoped index and compared 73 outputs per edit with rebuilding from the same rows. All 657 agreed. Two edits changed no observed output, so equivalence alone cannot validate semantic sensitivity. Preserve stable physical anchors. Re-pagination and end-to-end incremental extraction remain untested.

## Cost, timing and limits

Ten fresh processes per arm per panel under one logical CPU and 3 GiB address space locally. Each timed process reproduced its saved packets. Build includes reading the projected data and creating the index. Cold includes the first request, excluding Python imports and projection. Warm covers all requests after loading. Times in milliseconds are p50 / p95. Tokens count returned evidence text with o200k_base. Names-only lookups often abstained. Their latency and tiny packets should be read alongside their recall.

| Confirmation arm | Build | Cold | Warm | Evidence tokens | Peak KiB |
|---|---:|---:|---:|---:|---:|
| Buddy adapter | 50.45 / 51.92 | 54.75 / 56.19 | 3.801 / 3.880 | 0 / 28 | 98,496 |
| 2G adapter | 92.93 / 97.51 | 93.34 / 97.92 | 0.010 / 0.021 | 2 / 28 | 112,100 |
| Structured source | 87.93 / 88.76 | 88.55 / 89.39 | 1.119 / 5.208 | 85 / 202 | 98,488 |
| Coverage with labels | 97.58 / 106.71 | 98.79 / 107.95 | 1.709 / 5.879 | 99.5 / 218 | 100,088 |
| Frozen scoped with labels | 106.43 / 111.34 | 107.95 / 112.84 | 1.962 / 5.930 | 125.5 / 251 | 100,624 |

Projected source and annotated views took 6,896,400 and 7,202,305 bytes. New provider input, cached input, output and cost were zero. No Writer, new extraction, PDF conversion, production writes or execution rollout. The offline projections are experimental. They do not validate production serving latency.

The segment file covers the four source and annotated finalists. In the arm file, old is the 2G lookup, explicit and inferred rerank its pool. Lexical searches passages. Ranked changes only ordering. Structured returns four passages. Terra adds exact-line annotations. Phrase adds the extracted phrase to lexical search, continuity carries provisional table titles, coverage weights overlapping terms and conservative adds a margin requirement. Scope adds nearby records. Plus denotes saved annotations. Correct counts admitted exact anchors. Joint also requires the requested role and supporting quote. Subject and implementation are normalized name diagnostics. Timings and token pairs give p50 and p95. Intervals use proportions. Views overlap. Treat intervals as descriptive because related questions share rules.

## Decision

Keep the immutable source index and the simpler passage control. Drop automatic title promotion and unconditional expansion from the default proposal. Test cross-passage binding only after distinguishing an observable name from proof of a relationship. In particular, pair identical evidence with questions asking for different roles, remove only the governing clause and require the remaining mention to stay searchable without authorizing a claim. Preserve pending outcomes. Further model inference is deferred. Neither first-choice precision, ambiguity preservation, unsupported admission safety, protected regressions nor consumer sufficiency passed. Goal 3 remains held.

Candidate SHA-256 manifest `be610760ca9810c4fd27379735bea17c01cc81ac864312766980d9d7a8af2fe0`. Source, questions, answer keys and individual packets stay local.
