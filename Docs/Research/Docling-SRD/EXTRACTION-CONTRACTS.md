# Goal 2K · Which extraction contract preserves independently usable claims?

**2026-12-14 · No selection.** Explicit scope (D) led on supported atomic coverage and precision. It still fell 281 claims short of the 1,142 minimum. Its Sleep timing field lost a consequential prerequisite. Retain D for diagnosis and B as a simpler comparison. No contract earned adoption or a reduced-contract rerun.

[Study protocol](https://github.com/Drakosfire/DungeonOverMind/blob/0be4cd1361b538300a53dc9fb12ce5e4ee3cc3ce/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#goal-2k--find-the-simplest-faithful-extraction-contract) · [Source extraction](RELATIONSHIPS.md) · [Inventory origin](OFFLINE-GRAPH.md)

## Paired development study

| Arm | Retained meaning / 1,202 | Supported atomic / 1,202 | Supported / distinct issued | Ambiguities preserved | Consequential errors |
|---|---:|---:|---:|---:|---:|
| A · Saved prose | 1,130 | 43 (3.6%) | 304/333 (91.3%) | 3/5 | 12 |
| B · One assertion per text record | 1,111 | 570 (47.4%) | 898/931 (96.5%) | 4/5 | 4 |
| C · Subject, predicate, object | 1,037 | 755 (62.8%) | 1,024/1,139 (89.9%) | 3/5 | 2 |
| D · Explicit scope | 1,051 | 861 (71.6%) | 1,140/1,172 (97.3%) | 4/5 | 1 |

The 1,140 in D's precision numerator counts supported records. The 861 in its coverage numerator counts frozen inventory units independently recoverable from those records. A record can contain several bundled outcomes, a new observation or only part of a table tuple. More records alone cannot establish better coverage.

- **A → B.** 527 atomic gains and no atomic losses. B still bundled 541 units. The instruction alone helped but left different outcomes in the same sentence.
- **B → C.** 250 gains and 65 losses. Column values often survived while their governing note dropped. On page 21, 72 suggested scores lost the citation establishing their advisory status. Excluding the entire page gives C 95.9% precision and B 96.0%.
- **C → D.** 151 gains and 45 losses. Net +8.8 percentage points of atomic coverage (paired descriptive 95% interval +4.4 to +13.4). D attached all 72 values transitively to the governing note. Across the arm, 113 records referenced shared context with no cycles. Only six populated the unbound-role field. The gain cannot be attributed to any single field.
- **E deferred.** No arm met 95% supported atomic coverage, 99% raw precision, 95% ambiguity preservation, all critical probes and zero consequential scope errors together. No automated semantic admission or rollout occurred.

[Arm results and intervals](2K-arms.csv) · [Paired differences](2K-deltas.csv) · [Gains and losses](2K-changes.csv) · [Page and layout breakdown](2K-breakdown.csv)

## Where D still loses information

| First loss | Reviewed units | Example |
|---|---:|---|
| Bundled outcomes | 190 | Two independent ways to end Sleep remain in one object. |
| Missing or incomplete proposal | 123 | Page 77 alone lost 55 units. Several progression rows went unreported. |
| Inadequate citation | 27 | A continuation describes an effect without independently identifying its owner. |
| Scope | 1 | The repeat-save timing does not retain the failed first save as a condition. |
| Mechanical validation | 0 | Every D quote matched a local source line. |

Even perfectly separating the 190 bundled units would yield only 1,051/1,202. A second problem is whether the inventory survives at all. Of 287 units whose original evidence included table cells, B recovered 198 and D recovered 190. D recovered 147/242 heading-backed units and 524/673 text units. Page 77 and page 79 together account for 84 of D's 123 incomplete or absent proposals.

**Critical probes.** D preserved 10/10 Avatar units independently, including the per-draw limit and derived statistics. It kept the summoner symbolic. Mira retained 10/10 meanings with 8/10 independently usable, missing the separation of initial preparation and free-use recovery. Sleep retained 7/8 meanings and only 1/8 independently usable. The cited passage still contained the timing condition, but a consumer reading the separate timing field could request another save after an initial success. An exact quote alone cannot protect a consumer from that error.

All three live arms recovered four selected omissions from the original summaries. The probe counts test disclosed examples and cannot measure recovery of every omitted fact. [Probe results](2K-probes.csv) · [Uncertainty and omission checks](2K-diagnostics.csv)

## Time and cost

| Arm | Input / output tokens | Provider p50 / p95, seconds | Batch | Est. USD | USD per supported atomic unit |
|---|---:|---:|---:|---:|---:|
| A · Historical | 43,700 / 48,763 | 23.88 / 38.64 | Unknown | 0.287515 | 0.006686 |
| B | 44,976 / 83,973 | 36.82 / 72.95 | 313 s | 0.464841 | 0.000816 |
| C | 45,878 / 94,032 | 41.80 / 79.84 | 367 s | 0.516038 | 0.000683 |
| D | 48,144 / 122,394 | 58.61 / 103.19 | 482 s | 0.660114 | 0.000767 |

New spend was estimated at **$1.640993** across 66 calls, using the frozen pilot rates of $1 / $0.05 / $5 per million uncached input, cached input and output tokens. No cache hits, retries or failed pages. Of this estimate, $1.501995 came from output. The 22 original calls were replayed locally without new charges. No invoice reconciliation.

[Page receipts](2K-timing-pages.csv) include requested and returned models, costs and latency. End-to-end covers packet loading through response storage and initial validation. Deterministic verification was separately timed on replay. Historical end-to-end times are unavailable. Review windows in the arm file measure wall minutes from first packet preparation to the last review file. C and D overlap extraction. Approximate summed reviewer time was 2.5, 3.3, 3.2 and 3.2 minutes for A through D respectively. This is agent time, not estimated human effort.

## Reproduction and limits

1. Freeze the 22 unchanged single-page 2I packets and 333 parent proposals. Each of the 1,202 reviewed units keeps its original parent and ordinal. Preserve shared conditions and accept equivalent physical witnesses on the same page. Keep original composite units, requiring every constituent, and keep repeated witnesses under their original IDs. No denominator changes. This measures preservation relative to an inventory derived from A. It cannot establish source completeness.
2. Replay A. Run B, C and D sequentially with direct OpenAI `gpt-6.1-terra`, low reasoning, default caching and no automatic retry. Start page 232 then process remaining pages in ascending order with four workers. Use only the source lines, their native types or table coordinates and generic instructions. No answer keys, fixture names, example predicates or second extraction pass. B requires a single checkable assertion with exact evidence and uncertainty. C separates its endpoints and relationship. D adds scope, conditions, exceptions, timing, quantity, references and unbound roles, with optional local references.
3. Check exact quoted spans, schema and reference validity. Two C statements used intransitive verbs and had empty objects. The frozen validator rejected both despite valid citations. C therefore had 757 raw atomic hits and 755 validated hits. Its validated precision was 1,022/1,137. Other arms lost no records to mechanical checks. Keep the raw claims for review. Treat rejection as a validation loss.
4. Use three independent reviewers per arm, each assigned a disjoint page group. Withhold arm labels. Reviewers saw the source, inventory and issued records. Structure may reveal the format. Each item had one reviewer. Deduplicate issued assertions, include novel assertions in precision, and credit each inventory ID once. Score unsupported scope conservatively. Count bundled claims only toward retained meaning. Keep individual keys, adjudications, source and raw outputs local.
5. Compare each arm to A and its immediate predecessor with 5,000 paired page bootstrap draws, seed 20261214. These intervals describe variation across pages. Reviewer variation and model variance remain unmeasured. Layout refers to the parent evidence, with cell evidence taking precedence. Gains by cause describe the old loss and losses describe the new one.

**[Completed in 2L](OFFLINE-RECOVERY.md).** Use the corrected claim correspondence there for any paired comparisons. Original plan follows. Keep the shared-reference result. Follow the [capability audit](https://github.com/Drakosfire/DungeonOverMind/blob/b636fb3d2485ad45e94fdc9ddd1797b835c3eb4c/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#capability-audit-before-further-experiments). Reuse the existing table projector and its skip ledger. Compare them offline with the frozen A–D citations before considering new extraction. Count skipped grids separately from uncovered rows and missing governing evidence. Separately test whether each timed consequence carries its own trigger. Preserve the failure examples, and require fresh blind review before adoption.
