# SRD three-model qualification evidence

Decision: no-go for whole-book ingestion. Page-by-page GLM on Relace is the candidate, DeepSeek on DeepInfra the comparator. Writer is disabled.

- Frozen checkpoint: GLM covers 294/336 clauses across 12 finished pages. DeepSeek covers 296/336 including 23 clauses on a page whose mechanics timed out. Hy4 on Pearl Research timed out on all 12 initial object calls. A separate Fireworks probe produced graph evidence but timed out in mechanics.
- Both completed configurations preserve the 99 table rows. GLM's 41-case guarded replay preserves existing outcomes with 184 new proposals in replacement pages and 184 compilation gaps. The replay establishes regression preservation on the guarded path.
- Page-by-page completed 2/2 pages in 294.18 s versus 1/2 in 424.77 s pass-by-pass. Cache reads were identical across the five matched reported calls. Select page-by-page for completion and measured elapsed time.
- Historical checkpoint gross tariff estimates for cache reads are $0.001679 for DeepSeek and $0.00001183 for GLM. These are computed credits. Provider receipts include aggregate billed cost.
- Fresh GLM base: 12/12 finished, 53.66 s p50 and 81.25 s p95, $0.0098917575 billed, 121,450 uncached input tokens, 3,520 cached input tokens, and 67,025 output tokens. The 635.48 seconds of summed page wall time project to 5.35 hours and $0.30 for 364 pages at one worker. This base-only estimate excludes additive stat extraction, review, and recovery.
- Fresh correctness: Hydra's dependency direction, Tiny Hut's constant comparison, Ochre Jelly's damage-trigger paraphrase, and Oni's incorrect Dexterity save already violate the whole-book correctness gate. A supplemental stat pass can improve coverage but cannot establish that those independent rule defects are fixed.

## Fresh paired findings

- Physical p3 is a navigation negative control. The PDF has 195 index entries. The independent ledger listed 186 and missed nine confirmed in the saved fixed-layout PDF text. DeepSeek emits 47 individually cited destinations, all correct. GLM emits four summaries with incidental examples and zero individually structured entries. Both emit zero mechanics. The corrected denominator and per-entry adjudication are recorded in the paired index score.
- Independent replay gains lift GLM from 294 to 328 of 336 when combined counterfactually. The 34 clauses comprise Shield +1, focused Kraken-page stats +1, scoped owner recovery +6, Archelon attribution +2, owner carryover plus focused stats +14, and focused stats +10. These are separate interventions combined offline. The composite leaves correctness failures unresolved and has no integrated runtime measurement.
- Page 23 illustrates why both the source-table gate and rule gate matter. Both arms recover the same 24 cited rows. GLM's level-up mechanics place the unconditional gain of a Hit Die inside the rolled-HP alternative. DeepSeek keeps the grant separate. A valid table cannot compensate for the wrong state transition.
- Page 33 retains 43/43 Bard spell rows in both arms. The exact host agreement is 39 rows, with four continued cantrips supplied by each model. GLM uses the expended-use counter for Superior Inspiration and DeepSeek leaves the counter ambiguous in mechanics. The source requires the available-use counter.
- Page 56 host output matches across arms at 29 rows, including seven unresolved and five oath rows. DeepSeek increases bound main-list coverage to 25/32 with eight model-extracted rows. GLM covers 17/32. A source-only replay uses mixed header corroboration and separately cited p55 owner evidence to reach 32/32 without a provider call.

Checkpoint provider receipts report 143,261 uncached input, 17,664 cached input and 370,801 output tokens for DeepSeek. GLM reports 131,447 uncached input, 2,112 cached input and 73,028 output tokens. Hy4 has no reported usage for its failed calls. See the receipt audit for stage-level accounting and missing counters.

The frozen 336-clause ledger separates 150 rules, 80 stat records, 103 table rows, one table legend and two guidance clauses. GLM and DeepSeek recover 140/150 versus 139/150 rule clauses, and 48/80 versus 52/80 stat records. They tie on all table evidence. GLM recovers 2/2 guidance clauses and DeepSeek 1/2. The stat bucket is the largest remaining loss for both models.

The independent 99-row checkpoint regression contains 61 rows on p45 and 38 on p91. The host-only score is 81/99, with all 18 missing rows on p45. The matched models recover all 99 when their source-cited extraction is included. The two measurements cover different stages. In guarded behavior replay, GLM (12 replacement pages) and DeepSeek (11) keep all 41 outcomes. Each has a compilation gap for every newly extracted proposal: 184 GLM and 392 DeepSeek in those replays.

## Fresh qualification decision

Both models finished all 12 pages. DeepSeek took 203.44 s p50, 265.82 s p95 and $0.12602541672. Its provider receipts report 140,031 uncached input, 12,288 cached input and 381,858 output tokens. GLM's four focused stat calls added $0.0010964050 and 53.05 seconds of provider latency, including the billed page 300 response rejected by the output contract. These calls used 11,215 input tokens and 8,554 output tokens with zero cached reads.

The focused GLM pass recovers 59/72 ability triples across all four creature pages, including 12 with inline owner-heading corroboration. Base GLM mechanics recover 23/72 and base DeepSeek mechanics recover 36/72. The focused pass leaves page 300's 12 triples unadmitted and repeats Oni's incorrect Dexterity save on 312. GLM plus the focused pass projects to roughly $0.33 and 5.8 hours over 364 pages at one worker if the sampled page and stat-pass mix holds. The time estimate combines measured base page wall time with supplemental provider latency and excludes review, orchestration overhead for the sidecar, and recovery.

Use page-by-page GLM as the lower-cost development candidate and retain DeepSeek as comparator. Neither experiment establishes a challenger value win under the correctness-preservation gate. Whole-book ingestion remains held because the model outputs contain ruling-changing defects and the regression does not execute new proposals.
