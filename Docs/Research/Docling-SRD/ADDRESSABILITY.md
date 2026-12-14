# 2G · Can a rulebook registry expose the right destination?

**2026-12-14 · Hold automatic admission and dependency discovery.** All seven earlier misses were present in saved extraction. The new index improved blind recall and increased wrong bindings. Keep it experimental. [Prior control](https://github.com/Drakosfire/RulesIngestion/blob/449dd7e8b3078e46252d07f75e4d6c6982987673/Docs/Research/Docling-SRD/IDENTITY.md) · [Development iterations](2G-iterations.csv)

## First-pass qualification

Three independent reviewers saw only assigned PDF pages and inventory instructions after implementation freeze. Physical windows 35–41, 227–233, 258–264 and 344–350 were outside the development panel. Two of 28 pages belonged to the Terra pilot. This tests independent questions on an indexed book. It cannot qualify a new corpus. The 134 decisions included 110 positives with 104 distinct target occurrences, eight ambiguous labels, eight simulated withdrawals and eight distinct pairs. They covered prose, tables, grants, exceptions, nested items, cross-page ownership, embedded creatures and scoped assertions. A host mapped PDF anchors to native occurrences before scoring. All arms received identical requests. No tuning followed.

| Endpoint | Buddy | Frozen 2F | 2G | 2G Wilson 95% |
|---|---:|---:|---:|---:|
| Addressable with perfect choice | 100/110 | 100/110 | 105/110 | 89.8–98.0% |
| In candidate pool | 54/110 | 94/110 | 97/110 | 80.8–93.0% |
| Selected correctly | 21/110 | 75/110 | 89/110 | 72.6–87.2% |
| Correct among issued bindings | 21/21 | 75/81 | 89/105 | 76.7–90.4% |
| Ambiguity kept | 7/8 | 8/8 | 8/8 | 67.6–100% |
| Withdrawn definition pending | 7/8 | 7/8 | 4/8 | |
| Distinct pair separated | 1/8 | 6/8 | 6/8 | |
| All decisions | 36/134 | 96/134 | 107/134 | |

Intervals describe the sample. Repeated pages and labels limit independence. The acceptance gates were ≥99% addressability and precision, ≥98% discovery, ≥95% recall and ambiguity preservation, zero unsupported admissions, harmful merges and protected losses. Admission here means accepting a proposed lookup in the experiment. No production graph writes or downstream behavior runs.

2G answered 29/29 scoped assertions, 29/39 owners, 31/41 references and 0/1 same-identity probe. Correct on 87/104 after counting each target once, 83/98 singleton targets, 88/109 unique positive inputs and 89/108 excluding the most frequent table site. Without any table sites, 85/102. Three of five cell targets were correct. Median pool sizes were 0, 3 and 3 respectively, maxima 79, 84 and 84. Increased pool size alone cannot explain the gains over 2F.

**Failure ledger.** Five targets lacked addresses, eight were outside the pool and eight failed selection. Six discovery failures concerned qualified feature titles, two concerned a stat-block component. Thirteen incorrect positive bindings and three unsupported bindings on withdrawals produced 16 wrong decisions. One pair shared a single physical fragment and collapsed. Another pair lacked independent addresses. No safety claim follows from the six successful pairs.

2G gained 18 decisions and lost seven against 2F. Four previously correct owners changed to nearby clauses. Three withheld definitions were replaced with cells that mentioned them. Against Buddy the net was 74 gains and three losses. A matching row can describe access to a rule without defining it.

**Scoring sensitivity.** Four item anchors cited body text under an independently indexed heading, and two embedded entity anchors cited an internal stat row. A separate diagnostic accepted the relevant heading or title cell instead. Addressability reached 109/110 and correct bindings 93/105 (93/110 recall). 2F reached 78/110 and Buddy 21/110. Even this reading fails. One cross-page creature header was fused with fields under a previous entity. Keep the original scores. Exact occurrence, semantic identity and citation supporting an identity require separate fields.

## Trace before repair

For each of seven requests, verify the physical PDF, native Docling provenance, continuous fragment, exact packet line, saved Terra output, keyed payload and support link, then check the frozen registry. Six distinct targets were missing from the registry. Two requests concerned the same option. No new inference was necessary to expose them.

| Physical page | Requests | Surviving evidence | First loss |
|---|---:|---|---|
| 63 | 2 | Named option with a cost, packet line 11, Terra entity | Colon inside qualifier defeated label extraction |
| 64 | 1 | Trait name and value, line 43, grouped entity | No row key |
| 65 | 2 | Progression columns, line 3, level-specific values | No header keys |
| 236 | 1 | Named variant, line 9, structured alternative | No row key |
| 237 | 1 | Restricted option, line 28, structured reference and restriction | List item omitted |

Presence in a grouped claim differs from having a standalone identity. Preserve the 364-page index, the saved 121-page pilot, all 6,395 payloads, 16,325 links and 4,526/4,526 physical evidence records. Original 6,029 inputs and 32 sealed files verified. Each new occurrence links to a native fragment. All 9,562 nonempty cells matched their original rectangles and values. Six empty cells remain in source. No PDF reconversion or full semantic pass.

## Development and mechanism decisions

Freeze 246 development decisions plus 36 prior independent decisions, including both formerly unrepresentable pairs. Only the grader receives keys. Physical sites, observed label, kind of request and available column constrain discovery. A withdrawn destination is unavailable to all arms. Count every positive abstention against recall. Perfect-choice ceiling uses indexed addresses independently of ranking. Proposed matches and admitted matches are separate. Earlier controls use their issued matches as the admission proxy.

| Development | Address | Found | Correct selections / issued | Correct / admitted | Decisions |
|---|---:|---:|---:|---:|---:|
| Buddy | 240/247 | 191/247 | 126/130 | 126/130 | 147/282 |
| 2F | 240/247 | 234/247 | 232/243 | 232/243 | 260/282 |
| 2G | 247/247 | 247/247 | 244/248 | 244/247 | 278/282 |

No previously correct development decision was lost. Development precision and recall were both 98.8% (96.5–99.6%). That already failed admission. Freeze for independent diagnosis only.

- **Construction c1–c6.** Source-aligned proposal names added two positive addresses. Native table coordinates added four and enabled two pairs. Qualified options added none beyond the proposal pass. Short list entries added one. Retain operand pointers, sentence offsets, structural alternatives and normalized-name groups as evidence. Never merge equal names automatically. Row and column context can be read through native spans. Carry governing notes as possible context until their scope is established. Shared source lines are weak evidence for individual cell ownership.
- **Discovery.** Keep the normalized name index, add an auxiliary occurrence index, then test nested scope, repeated headings, siblings and column context. The extended lookup found six more positive targets. Nested search added five, repeated headings two. Nearest clause alone lost 17 decisions. Structural kind preference gave no further gain. Preserve the broader candidate set when ranking. A matching parent name does not prove the subtype.
- **Ranking and admission.** Prefer explicit table references, qualified definitions and supported continuations. Reject broad distance filtering (15 losses) and blanket refusal to resolve nested owners (16 further losses). Restrict the column guard to nearby governing scope. Test remote mentions and direct headings against incremental withdrawals and conflicts. The final two changes restored update behavior with unchanged development totals. The guard still failed on unseen withdrawals. Do not deploy these heuristics.
- **Similarity.** On 24 fully aligned contested positives, saved MPNet vectors gave nine correct unique leaders, 11 wrong and four ties. Keep semantic ranking diagnostic.
- **Selective interpretation.** Nineteen ambiguous ownership requests exposed both a named clause and a distinct parent. Direct OpenAI requested and returned `gpt-6.1-terra` at low effort. Terra chose correctly on 4/19 versus 16/19 deterministic. Three gains cost 15 regressions. Overall 232/247 versus 244/247. One successful batch took 5.759 s with 1,693 uncached input, zero cached input and 124 output tokens. Estimated $0.002313 at the pilot rates. An earlier connection failed before receiving usage. No Writer, no inference in confirmation. A more explicit request for the relevant level of ownership should precede another model comparison.

The iteration CSV reports gains/losses in that order against each control, parent and best retained result. Construction rows progressively enable projection stages. Timing columns are milliseconds, RSS is KiB and bytes include the projected evidence view. The semantic and paid diagnostics above were separate. The experiment keeps the original input and output packets local.

## Performance and updates

Ten shuffled fresh processes per arm per panel, one logical CPU and 3 GiB address-space limit locally. Times in ms, p50 / p95. Cold begins with loading projected rows after imports and includes the first lookup, an unnamed owner in confirmation. Warm has no answer cache. These are local measurements.

| Blind | Load and build | Cold | Warm | Median peak KiB |
|---|---:|---:|---:|---:|
| Buddy | 10.10 / 10.60 | 10.10 / 10.60 | 3.817 / 4.043 | 58,746 |
| 2F | 32.70 / 36.61 | 32.75 / 36.70 | 0.0028 / 0.0116 | 65,334 |
| 2G | 52.77 / 53.54 | 52.84 / 53.63 | 0.0086 / 0.0386 | 70,388 |

Development 2G cold 57.42 / 59.74, warm 0.009 / 0.039. Earlier 2F blind cold 33.05 / 35.43 and warm 0.0043 / 0.1296 used a different inventory. Prefer the paired rerun. The compact 15,501-record view used 3,066,702 bytes versus 13,923,978 for rows plus research metadata. Keep bulky evidence off the lookup path. Do not persist duplicate labels as canonical entities.

Nine controlled edits matched fresh reconstruction, with zero unrelated changes. Later definition, rename, alias, conflict, repeated ability, owner correction, assertion supersession, evidence removal and pending resolution invalidated 3–15 of 190–191 requests. Single observations took 0.078–0.826 ms versus 57–64 ms for full rebuild. Tests use stable projected anchors. Arbitrary cell edits, re-pagination and production concurrency remain unqualified.

## Decision

**2H · Distinguish what a reference names from what supports it.** Ask for a governing entity, local implementation, assertion or source occurrence explicitly. Split the benchmark’s owner request into those roles before tuning. Distinguish a table mention from a definition and require independent evidence before promotion. Fix fused source boundaries only where the saved evidence requires it. Preserve the controls, repeat withdrawal tests and require fresh independent confirmation. Keep Goal 3 held.

Implementation seal `12c9f9329173ab9a668979081bbb6f0770214a279bd59716041f2906c6ea9a33`. All three arms reproduced both panels exactly.
