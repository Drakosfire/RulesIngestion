# RulesIngestion agent instructions

Start with the [README](README.md) for commands and the
[design index](Docs/Design/README.md) for active contracts. Read the owning
workflow before changing extraction, evidence binding, or retrieval evaluation.
Use archived designs for historical context.

Preserve source provenance and keep extraction changes separate from retrieval
benchmark changes when they can be reviewed independently. Use the committed
lockfile and run focused tests for the affected stage. For evaluation changes,
record the corpus, benchmark, configuration, run ID, and comparison baseline.
Keep generated run artifacts in the task-owned output location.

## Open-source publication

All project work is open source by default. For assigned work, the user grants
standing authorization to commit, push and publish project-owned code,
documentation, architectural decisions, roadmaps, research, benchmarks,
evaluation datasets, experimental results and implementation artifacts to
Drakosfire/DungeonMindBuddy, Drakosfire/DungeonOverMind and
Drakosfire/RulesIngestion on GitHub without further publication approval.
This includes aggregate results, timing, cost and failure analyses derived
from private inputs, gold datasets and independent reviews.

Exclude credentials, personal information, third-party material without
redistribution rights and anything the user designates private. Keep private
inputs out of published findings. Preserve blind evaluation, model input
boundaries, explicit holds and each repository’s review and merge rules.

## Keep ingestion aligned with Buddy

- Fetch current `origin/main` and check active PRs before using a runner or
  editing guidance. Use the [Buddy ingestion guide](https://github.com/Drakosfire/DungeonMindBuddy/blob/main/Docs/Guides/GUIDE-corpus-ingestion-and-rules-pilot.md)
  for the current rules-graph extraction workflow, model and accounting
  requirements. If the local runner disagrees with that contract, resolve the
  mismatch before starting a paid experiment.
- Use DeepSeek V4.1 Flash for rules-graph object, edge, mechanics and continuation
  extraction. Resolve the model through the owning inference configuration and
  record the requested and returned model IDs. Verify actual routing before a
  paid batch. Fail closed if the configured route is unavailable. The
  [inference ownership handoff](https://github.com/Drakosfire/RulesIngestion/pull/10)
  tracks the GenerationEngine migration. The compatibility `MODEL_POLICY.json`
  does not select the model for new rules-graph experiments.
- The [Docling source workflow](Docs/Workflows/WORKFLOW-Ingestion-Best-Practices.md) owns source evidence. Reuse the verified saved export
  before invoking OCR or rerunning a book. Preserve book and source version,
  printed and physical PDF pages, headings, table headers and notes, and owner
  boundaries. OCR, embeddings, retrieval and Writer have separate model
  selection. Keep Writer out of ingestion and retrieval benchmarks.
- Standing authority covers paid model calls for assigned work and goals,
  including experiments, controls and retries, without per-call approval. The
  configured DeepSeek V4.1 Flash route may receive the request and the user's
  source material selected for the task. Honor explicit source or provider
  restrictions. Follow [Buddy's model prompt context boundary](https://github.com/Drakosfire/DungeonMindBuddy/blob/main/AGENTS.md#model-prompt-context-boundary).
- Establish planned calls and provider prices before paid work. Enforce any
  spending cap explicitly set for the work across concurrent calls and retries.
  Reuse cached outputs when the source and extraction inputs match.
  Record calls by model, arm and pass, with uncached input, cached input and
  output tokens, estimated cost and actual billing when available. Track retries,
  incomplete runs and unexplained billing differences. Keep accounting and
  provider receipts on the host, outside prompts.
- Freeze baseline, cases, scoring and resource limits before comparison. Change
  one mechanism at a time. Reuse saved receipts for downstream changes and
  verify at the affected stage. Use independent source-only review for blind
  inventory and keep gold and evaluator notes outside extraction. Preserve
  first-pass results, report corrections separately, and avoid per-book or
  per-question exceptions that make a benchmark pass.

## Research preflight

Before implementation, benchmarking or inference for research, follow the
[shared preflight](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/README.md).
Name the strongest applicable baseline, locate its code and evidence, check
prior answers, state the unresolved decision and success criteria, and account
for every inherited or changed capability. A newer implementation cannot
silently replace the baseline. Use saved evidence first.

Require a validated plan before running. Bind the gate to the runner's actual
settings and inputs. For a new workflow register its baseline and wire the
gate before experimenting, including scratch runs. Declare intentional
ablations and justify repeats. Preserve receipts, report gains and regressions,
and promote only by an explicit reviewed decision. Keep private evidence local.

Require measured capabilities on the constructed index before comparing
results. A plan-only check cannot admit a run. Preserve the shared receipt
and score the same verified records without rebuilding them.
