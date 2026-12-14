# Goal 4D · When to ask Terra about continuity

**2026-12-13 · Hold Goal 5.** Use deterministic validation as the next research control. Leave the adapter and graph inputs unchanged. The strongest constraint is which fragments we offer for judgment. A correct decision about a pair cannot restore a missing third fragment.

[Goal 4C](GOAL-4C.md) · [Aggregate results](metrics-4d.csv) · [Paired scores](continuity-4d.csv) · [Decision](../../Design/DECISION-Docling.md)

## What the PDF established

Three independent PDF reviewers received shuffled source anchors without candidate decisions. All 80 cross-page text items from the saved 364-page SRD 5.2.1 export were audited. Each item has two provenance spans. First labels classified 61 correct paragraph or field continuations, 17 incorrect concatenations of separate fields or paragraphs within one entry, two wrong-owner sidebar joins and no ambiguous pairs. This classification concerns the proposed join alone. The separate completeness audit found additional missing context.

- Text 87 crosses pp. 7–8 into a sidebar title. The original paragraph resumes at 94. Text 459 crosses pp. 21–22 into a sidebar body. Its heading 461 is classified as furniture. The actual continuation is 462. Both repairs require rejecting one connection and finding another.
- Texts 4119, 4470 and 4934 span or flank spell fields on pp. 147, 158 and 172. Components and duration survive as page headers 4121, 4454 and 4936. Two of the 17 same-entry cross-page errors and one column control therefore also have incomplete body context. A split alone does not restore these fields.
- On pp. 266–267 the printed hyphen and line transition in 5-foot-wide are absent in text 7996. Native offsets [0,104) and [105,175) cannot address the 173-character string accurately. The unique start of the next printed fragment supports [0,103) and [103,173). The same offset pattern affects 2350 on p. 94 (split at 58), 8723 on p. 279 (275) and 10614 on p. 311 (163). Preserve the original string and boxes. These proposals do not repair lost punctuation.
- All 220 endpoint provenance references were unchanged. Comparison to PDF spans by box and normalized letters/digits matched 216/220 native slices and 220/220 proposed slices. The remaining two out-of-panel offset repairs also matched both sides. Normalization does not establish exact printed punctuation. Original PDF, saved export, source manifest and Goal 1 packet and citation hashes verified. No corrected output published.

## Available machinery

The installed Docling 2.158.0 [reading-order predictor](https://github.com/docling-project/docling/blob/main/docling/models/postprocessing/reading_order_rb.py) skips furniture and several other labels between text candidates and uses position and punctuation to predict joins. The [assembly stage](https://github.com/docling-project/docling/blob/main/docling/models/stages/reading_order/readingorder_model.py) combines text while retaining [provenance](https://docling-project.github.io/docling/reference/docling_document/). The standard pipeline can use page separators for ordering. We found no exposed switch for validating individual joins. Filtering the saved document to either page still returned the entire 290-character item 459. The current code explains a plausible failure mechanism without proving the original conversion trace.

Use native spans, content layers, order and saved heading paths. PyMuPDF supplies style and filled rectangles around candidate fragments. No OCR, conversion, layout reconstruction, semantic rules extraction, Writer or graph work. A read-only postprocessing view suffices for this test. Changing the assembly stage would add a conversion dependency.

## Frozen design

In addition to the 80 joins, review eight column joins, eight sidebar contrasts, six interrupted returns and eight adjacent probes (one furniture boundary). Split 58 development and 52 withheld labels stratified by case type and relationship. Known cases preferentially entered development. This tests new judgments within a familiar book. Two blind pairs shared an endpoint with development (8 and 99). Removing both leaves all three repair arms correct on 50/50. Pages were not disjoint.

A uses native item membership. Distinct items use equality of frozen 4C paths to distinguish a shared entry from a different owner. That proxy is external to Docling. B uses punctuation and case, endpoint type styles, panel changes and boxed interruptions. C sends every pair to direct OpenAI gpt-6.1-terra with low reasoning. D uses B except at panel changes or intervening labels. Terra can choose only a relationship and a resumption boolean for an existing outside fragment. All requests used the same schema and instructions, with no gold, filenames or review notes. D reuses matching C receipts. No second provider dispatch.

On development, starting with 16 errors, checking unfinished lines and lowercase starts left 14. A changed style before uppercase text left eight. Separating panel transitions left two. Generic terminal punctuation reduced this to one but was too broad. Replace it with a check for an intervening boxed heading and matching outer styles. This cleared both remaining errors. Broader inference routing used 23 rather than 11 development calls with no pair gain. Freeze before blind dispatch. Retain the 13-line deterministic decision and routing function in local research only. Removing the redundant branches reproduced all 110 decisions and routing flags. The common packet builder is 48 lines plus the panel check. Inference adds a client, prompt, schema and receipt handling. No runtime dependency or redundant production pass retained.

## Results

| Arm | Pair decisions /110 | Blind /52 | False joins / missed joins | Relative owner /110 | True returns /6 | False returns |
|---|---:|---:|---:|---:|---:|---:|
| A native | 82 | 40 | 21 / 5 | 101 | 0 | 0 |
| B deterministic | 110 | 52 | 0 / 0 | 110 | 6 | 1 |
| C full Terra | 110 | 52 | 0 / 0 | 110 | 6 | 1 |
| D selective Terra | 110 | 52 | 0 / 0 | 110 | 6 | 1 |

Native pair precision/recall was 67/88 and 67/72. All repairs achieved 72/72 on each. The optional return test offered 11 outside fragments. Four true returns also appear as primary probes. Deduplicating by source and destination gives A 67 true, 21 false, seven missed. B/C/D each have 74 true, one false and none missed (98.7% precision, 100% recall). Blind links alone were 37/37 for all repairs. The return check uses reviewer notes and is secondary to the frozen pair score.

B falsely resumed an ended paragraph at Hazards on p. 12. The terminal period was followed by a quote. C and D avoided that error but joined a new Healing paragraph on p. 17. Both mistakes were on development. No losses of previously correct primary pairs. The full and selective models made identical decisions including return choices. B is cheaper and has one different regression. Our 4B and 4C paths and ends remain unchanged (50 vs 59 of 72 on the older panel, 38 vs 63 of 72 on the newer panel). No arm rebuilt hierarchy. Strict reviewer title agreement on the common input was 142/220 leaf and 102/220 full paths. Reviewer conventions differ for inline labels and abbreviated ancestry. Treat this as a diagnostic. Correct relative ownership does not certify a complete heading chain.

A fourth independent reviewer searched eight PDF pages for overlooked boundaries without seeing the inventory. Of eight true splits, three were primary pairs and two were available as returns. Two had already been merged on the same page but had inaccurate offsets (279 and 311). One genuine split after a colon on pp. 310–311 (10583 to 10585) was outside the candidate list entirely. All eight negative controls were distinct items outside the challenge set. These checks are separate from the 110 and were never sent to Terra. No claim of exhaustive omission recall. Two of the five reachable splits were the disclosed interruptions.

## Performance and accounting

One serial worker. Local process replay from saved export and cached hierarchy, with actual per-request elapsed time added for routed calls. This is an estimate of integrated latency. The provider ran separately. Median and nearest-rank p95 are per pair, excluding startup. Wall includes load. RSS is peak local process memory, the separate API worker peaked at 72 MiB.

| Arm | Calls | Input / cached / output | USD estimate | p50 / p95 ms | Wall seconds | Pairs/s | RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 0 / 0 / 0 | 0 | <0.001 / 0.004 | 0.445 | 247.4 | 196.6 |
| B | 0 | 0 / 0 / 0 | 0 | 5.73 / 80.95 | 2.29 | 48.0 | 197.7 |
| C | 110 | 40,966 / 0 / 2,413 | 0.053031 | 1,443 / 2,387 | 164.17 | 0.67 | 197.0 |
| D | 19 | 7,311 / 0 / 766 | 0.011141 | 5.83 / 2,390 | 39.74 | 2.77 | 196.3 |

C returned the requested model on 110 calls, 161.89 s total provider wall. No retries. At [standard rates](https://developers.openai.com/api/docs/pricing) of $1/$0.05/$5 per million uncached/cached/output tokens, estimated spend was $0.053031. Responses supplied no billed charge. D would route 17.3%, reducing calls 82.7% and estimated cost 79.0% without improving tail latency. D incurred no additional bill. Aggregate CSV timings include common evidence collection for every arm, exclude process load and use original receipt times. The table above uses separate arm replays so A pays no PDF feature cost.

The entire book's 80 cross-page candidates alone used 80 calls, 111.39 provider seconds and $0.03672 for C. D would use four calls, 8.11 seconds and $0.002115. A broader screen of all 232 two-span text items (80 cross-page and 152 same-page) took 2.68 s locally after load and flagged the same four. At the eight column probes' mean rates, extending C to those 152 would total about 316 seconds including screening and $0.106. D projects about 11 seconds and $0.0021. A and B have zero provider cost. This scenario excludes 18 three-span items and as-yet undiscovered splits. A complete repair cost cannot be estimated from this sample.

## Decision

Pair and measured link thresholds passed. Zero silent consequential errors and end-to-end source completeness failed. Keep Goal 5 blocked. Test candidate discovery against a source-first inventory of every page and column transition on a small unseen panel. Include punctuation such as colons, panel exits, overlooked furniture and genuine running headers. Measure candidate recall before buying more judgments. Reject broad automatic resumption until independent evidence supports it.

Local evidence under Projects/.codex/rules-cite-edge-admission/scratch/goal4d includes initial.sha256, provider.sha256, candidate.sha256, reviewer inventories, packets, receipts, tuning.log, bench.log, audit.log, census.log, regression.log and SHA256SUMS. Original gold, source text and provider identifiers remain local.
