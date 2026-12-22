# SL6 rerun · isolate packet ceilings

[Original results](SL6-results.md) · [Registration](https://github.com/Drakosfire/DungeonOverMind/blob/194dac4d/Research/preflight/sl6u.md)
· [Frozen comparison](uncapped.json). This is a paired sensitivity analysis.
Both panels were seen in SL6. Do not claim new blind qualification.

## What changed

- A retains the original librarian scores, including stopped cases.
- H replays the original heading choices. It takes the complete union of
  grounded rows. No title-count, row-count or serialized byte ceiling
  rejects a packet or drops a row. All original delivered aliases must
  match. This isolates what the host refused to deliver.
- U also changes the instruction from “Use at most 18 distinct exact titles”
  to “Use distinct exact titles”. It runs the same librarian once per case.
  This measures the requested configuration including resampling variation.
  Do not attribute a specific new heading to the prompt change alone.
- B and C use the identical traversal and ranking. Verify the entire saved
  search trace and restore all reachable rows in the original order before
  delivery. Retain the two hops, printed-name ambiguity handling and exact
  matches. This removes the delivery ceilings without redesigning discovery.

Keep the 24-case evidence comparison and the same twelve-case A/C panel.
The generalized extraction and audit use the original prompts. Reuse an
old judgment only when the exact alias map, entry and bound index match.
The same packet under two new arms shares a single response. Persist origin
in sources.json. A separate independent review covers every new output.
Do not reinterpret an omitted or unavailable premise as a model error.

## Reproduction

Use the [SL6 environment](SL6.md), immutable original scratch directories
and U pointing to scratch/sl6u. The shared gate checks source digests and
the saved score before each stage. See scripts/sl6_uncapped.py for request
construction and semantic_lifting/bounded.py for the ranking and scorer.
The cache uses exclusive attempt markers and an isolated ledger. Preserve
the original SL6 run. Never rerun inference as a shortcut to offline scoring.

For a new offline replay copy dev/, test/, seal.json, usage.jsonl,
budget.sqlite and reviews/ to a fresh U. Preserve file names. Use the
pinned interpreter. The export and report stages do not dispatch model calls.
The provider window and shared financial reservation remain in effect.
No manual fill, search fallback or corrective inference.

```bash
python -m pytest -p no:cacheprovider -q tests/semantic_lifting
"$PILOT" -m scripts.sl6_uncapped export
"$PILOT" -m scripts.sl6_uncapped report
"$PILOT" -m scripts.sl6_uncapped_verify
```

For each changed output, assign dispositions and required IDs to distinct
assertions in the same SL5 group format. A composite needs evidence for
each qualifier. Compare dev-score, test-score and downstream JSON against
the sealed study. Keep the exact cases, evidence and judgments on the host.
