# 2M · Deterministic evidence construction

**2026-12-14 · Retain for development. Hold graph admission.** [Native grid and index](https://github.com/Drakosfire/RulesIngestion/pull/45), [citation rebinding](https://github.com/Drakosfire/RulesIngestion/pull/46) and [review-only rows](https://github.com/Drakosfire/RulesIngestion/pull/47) landed sequentially. Use the [maintained workflow](../../Workflows/WORKFLOW-Ingestion-Best-Practices.md#native-evidence-before-semantic-extraction) and [capability inventory](../../Design/DECISION-native-evidence.md). No new inference, PDF conversion, Writer or execution.

## What was preserved

Use the verified 364-page Docling export, the source-derived 4F heading paths and continuation candidates, and 22 pages of frozen proposals. The input manifest SHA-256 is `7f04fe6b711b9d291192ff2e5b3ceb0b62273efb51edf33d33232277f57eefef`. The saved 2L ledger corrects the older lexical versus numeric ID ordering. Validate each original record and transitive reference, follow its paired claim IDs and require the original physical evidence. Compare tuples by native addresses, values, heading, header paths, literal member spans and governing notes. Evaluate ordered ancestors separately. No reviewed mapping enters construction.

| Arm | 2L supported | Native alone | With 4F | Lost with 4F | Evidence only | Prior → current alerts |
|---|---:|---:|---:|---:|---:|---:|
| A summaries | 224 | 224 | 224 | 0 | 4 | 34 → 32 |
| B atomic text | 637 | 637 | 637 | 0 | 20 | 20 → 18 |
| C relationships | 882 | 865 | 882 | 0 | 18 | 26 → 24 |
| D explicit scope | 975 | 972 | 975 | 0 | 6 | 27 → 25 |

All 4,808 paired decisions reproduced. The gate measures retained evidence for previously reviewed claims. It does not rescore semantic precision, establish whole-book recall or qualify a new ruleset. Without the saved structural index 20 supported arm/claim pairs lose ancestor evidence. The index is an explicit, source-pinned data dependency. This does not demonstrate regeneration of the 4F paths from flat Docling headings.

No new semantic owner assignments. The 25-grid replay retained all 140 indexed tuples and the 13 held grids. Two previous structural warnings per arm cleared after physical header verification. Uncited-cell alerts remain. Same-page notes, repeated headings and neighboring paragraphs remain candidates unless independently supported. Review-only row suggestions are separate from the alert count. Prior review and implementation took a combined 6 min 40 s. No isolated human review times are available for either run.

## Older table fixtures

| Fixture | Direct | Additional candidates | Unresolved |
|---|---:|---:|---:|
| Development, pp45 and 91 | 81 | 18 | 0 |
| Continuation, p56 | 22 | 15 | 0 |
| Previous challenge, p39 | 60 | 5 | 0 |
| p80 | 35 | 47 | 0 |
| p178 | 9 | 0 | 4 |
| p232 | 0 | 0 | 6 |

The first two controls compare to saved historical outputs. The challenge uses the earlier 166-row independent PDF inventory. Exact owner, header and row tuples are compared with whitespace and punctuation normalization. No unmatched rows in these fixtures. The all-data header on p178 and embedded stat grid on p232 still need review. The 52 additional challenge candidates cannot be counted as admitted rows. The [earlier table experiment](../../Learnings/SRD-Cache-and-Tables/tables.md) used different admission criteria.

## Performance and reproduction

Ten sequential fresh Python 3.13 processes on the same workstation, commit `694611f`. Each loads the full export once, indexes 364 pages, binds all four saved arms on 22 pages and scores the replay. No disk cache eviction. Wall time includes startup, input verification, evaluation and ledger output. Component times exclude evaluation. Linux peak RSS sampled before loading evaluator judgments.

| Stage | p50 ms | p95 ms |
|---|---:|---:|
| Read, digest and decode | 81.3 | 84.0 |
| Physical index excluding table projection | 26.2 | 27.7 |
| Native table projection | 30.6 | 35.7 |
| Context and review candidates | 56.5 | 60.1 |
| Bind proposals and compute alerts | 21.9 | 22.7 |
| Integrated construction and reconciliation | 244.3 | 254.5 |
| Complete replay process | 351.8 | 367.5 |

Median integrated throughput was 1,490 indexed pages/s with only 22 pages of proposals. Median within-run per-page binding p50/p95 was 0.65/2.42 ms across all arms. Peak RSS was 123.8 MiB. 2L measured 1.615 s through overlays and 3.40 s through verification across 22 pages. The work and serialization boundaries changed, so do not extrapolate a production speedup. Repeated ledgers matched, including a clean standard-library run without a research import path.

From the repository root, with the private bundle directory assigned to `BUNDLE`, use fresh output paths.

```sh
python -S -m scripts.replay_native_evidence "$BUNDLE/inputs" paired.json --plan "$PAIRED_PLAN" --evidence "$BUNDLE/benchmark/0.json"
python -S -m scripts.replay_native_evidence "$BUNDLE/inputs" native.json --native-only --plan "$ABLATION_PLAN" --evidence "$BUNDLE/benchmark/0.json"
python -S -m scripts.compare_native_tables "$BUNDLE/inputs" "$BUNDLE/fixtures.json"
python -m pytest -q tests/test_native_source.py tests/test_native_evidence.py tests/test_table_candidates.py
```

The bundle contains the saved export, book/version metadata, structural candidates, physical line map, A–D proposals, original alerts, frozen coverage and review ledgers. Keep evaluator inputs private. Source-only construction uses just the export and metadata. The optional sidecar supplies structural context. No scratch directory is imported.

## Decision

Retire the research HTML parser, repeated packet scanning and per-arm reconstruction from the active evidence path. Preserve the old replay as a control. Keep the separate packet adapter for existing callers. Do not port corpus-specific parsing, silently inherit owners or assume a printed dash means zero.

D still has 196 bundled outcomes, 30 incomplete proposals and one scope error. Its six evidence-only outcomes are included in the bundles. The missing trigger for Sleep still prevents admission. Investigate the twelve class associations already present as unbound names offline. Require a separate decision for semantic work and fresh blind qualification before adoption.

## Research preflight

Set DUNGEON_RESEARCH_ROOT to the absolute path of a trusted current
DungeonOverMind checkout. Follow the [shared research contract](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/README.md).
Reuse the saved 2M results first. For a justified repeat, copy
`scripts/research/native-4f.json` and `scripts/research/native-only.json`
to local PAIRED_PLAN and ABLATION_PLAN paths. Update the decision and add a
specific repeat_reason to each. The examples deliberately reject routine repeats.
Replace the output filename with --check for validation only. Native-only must
declare removal of 4F. Keep the original pinned results untouched. Old commands
in the offline bundle predate this gate. Run the focused admission test with
`python -m unittest discover -s tests -p test_replay_preflight.py`.

### Construction verification

Use DungeonOverMind #142 or later. The check flag validates the plan only.
After construction the shared gate requires populated grids, headers and rows,
bound records in all four arms and exact physical citation round trips.
The 4F profile must also add headings beyond the native path. Only then
does the comparison read the reviewed witnesses. Reuse the verified objects.

The saved paired and native-only replays each produced 117 populated grids,
1,314 entries, 463 populated header columns and 10,175 citation bindings.
4F added headings on 14,349 items versus zero for native-only.
The explicit ablation still lost 17 C and three D claims. These checks
detect inactive capabilities. Claim correctness remains a separate comparison.
