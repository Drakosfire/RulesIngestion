# SRD whole-book checkpoint decision

**No-go for whole-book extraction with the frozen source bundle.** The checkpoint completed 12 paired pages and adjudicated all 336 PDF-first records per arm. Both arms repeatedly miss stat-block fields at Stage A. A separate page-slicing defect moves continuations outside their physical citation.

| Metric | Candidate | Control |
|---|---:|---:|
| Strict coverage | 256/336 | 214/336 |
| Strict coverage on 11 pages with both arms completing | 218/298 | 214/298 |
| Partial / missing / ruling-changing errors | 17 / 63 / 0 | 14 / 107 / 1 |
| Page p50 / p95 | 32.81 / 58.05 s | 45.86 / 75.78 s |
| Recorded cost | $0.04065 | $0.04399 |
| Failed page attempts | 0 | 1 |

The control's p. 91 edge decode failure accounts for 38 groups. On the three randomly selected pages with source alerts the candidate trailed 36/78 to 39/78. Independent review of four creature pages found 41 stat-block records missing in both arms behind image placeholders. Kraken and Lamia AC and HP survive raw and ordered Docling and disappear at Stage A. Seeming's duration survives in Docling with a p. 161 character span and enters the p. 160 surface instead. The audit found 77 fragments with the same neighbor-page mismatch signal.

The isolated graph replay replacing sampled pages preserved 41/41 behavioral outputs. All 306 new rules fell outside the current executable compiler, so the behavioral result demonstrates non-interference with existing cases and gives no executable coverage credit to new rules.

The candidate processed 106.8 pages/hour with one page worker. A linear extrapolation to 363 rules-evidence pages is 3.40 hours and $1.23 in provider cost. The paired experiment cost $0.08464. The extrapolation excludes source repair, review and future retries. Difficult pages are overrepresented and throughput on a different worker count is unmeasured.

The cheapest reconsideration test is offline. Replay the saved Docling export with source text corroboration in stat-block image regions and physical character-span slicing. Require recovered Kraken and Lamia fields, Seeming ownership and duration on the correct page, and preservation of Shield, the checked table rows and creature boundaries. Include randomly selected flagged and previously clean pages before paying for another checkpoint.

## Evidence

- [Page and clause coverage](checkpoint-coverage-summary.json)
- [Provider receipts by pass and page timings](first-pass-resource-audit.json)
- [Whole-book estimate](full-srd-estimate.json)
- [41-case behavioral replay](checkpoint-behavior.json)
- [Source replay and conservation gates](inline-owner-corroborated-verification.json)
- [Kraken and Lamia source-stage comparison](checkpoint-p303-stat-loss.json)
- [Druid table geometry replay](checkpoint-p45-recovery-counterfactual.json)
- [Frozen scoring contract](checkpoint-scoring.md)
- [Local audit ledger, validator, review queue and checkpoint receipt index](evidence-index.json)
