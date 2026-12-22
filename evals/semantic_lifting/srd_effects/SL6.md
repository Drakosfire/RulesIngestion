# SL6 · Reproducing the bounded selection study

[Design principles](../../../Docs/Design/PRINCIPLES-Semantic-Lifting.md) ·
[SL5 baseline](SL5-results.md) · [Manifest](bounded.json) ·
[Freeze](bounded-lock.json) · [Registration](https://github.com/Drakosfire/DungeonOverMind/blob/db82d2f0/Research/preflight/sl6.md).

## Read this before another experiment

Use the saved automatic 3B snapshot with its original passage keys.
The producer projects **directed passage pairs** from exact subject
matches to objects or references and co-citations. The projection has
already lost information. Precision L has reviewed roles on a different
benchmark. Its ranking, reviewed links and specialized routes are not
present in this runner. The study borrows the bounded traversal pattern.
The [2H role finding](../../../Docs/Research/Docling-SRD/ROLES.md) still applies.

- A replays the SL5 librarian's cached answer by prompt signature and
  checks every nonempty development packet against its sealed original.
  A missing packet stays a failure. For diagnostics count reachable rows
  before its heading and breadth checks.
- B seeds every grounded row under the exact normalized heading. Follow
  outgoing passage links for two hops. Rank existing graph links first,
  then prefer less connected parents and stable source IDs.
- C adds longest normalized heading matches at each token position in
  evidence quotes, one to seven tokens, at most six destination passages
  per name. Larger sets are recorded as ambiguous. Each hop can expand
  again. Candidate links are retrieval hints. A match on a common word
  can be spurious. Retain paths for manual review.
- All arms deliver the same proposal format, up to 800 rows and under
  500,000 UTF-8 bytes including the entry and aliases. B/C omit excess
  rows. The search frontier can exceed the delivery limit. Distinguish
  a nonempty truncated packet from a hard stop. The proposal audit has
  its own inherited context check.

## Review and replay map

Use the [SL5 environment](SL5.md) and set SIX to the neighboring private
scratch/sl6 directory. Use the pinned Buddy interpreter with the local
graph dependencies and current registered DungeonOverMind gate. Keep
the baseline, inventories, reviews, packets, responses and receipts local.
Use fresh directories for replay. No stage overwrites a different result.

1. Read semantic_lifting/bounded.py for selection and scripts/sl6.py for
   the gated construction, original replay and exact premise scoring.
   A source reviewer records alternative sufficient quote sets per atom
   under the cited passage IDs. Require all members of at least one set
   at the referenced owners. Do not use mere passage overlap.
2. Run the offline dev stage in a fresh SIX containing dev-support.json.
   Compare its digests to the lock. Never use this set again as blind.
   The selection tie-breaks are complete cases, hits, fewer hard stops,
   fewer bytes and alphabetical arm. Freeze 76e853b preceded unsealing.
   The first source export stopped at inventory validation because the
   sealed file held six family pairs. Commit 1ffcc07 changed only input
   decoding and its checksum. No ranking or treatment changed.
3. scripts/sl6_blind.py exports source material for an independent rubric.
   Cross-check printed continuations in the full saved passages. Keep the
   original family mapping for reporting. The source reviewer does not
   see packets. The support stage exports only inventoried source quotes
   to a separate reviewer. Evidence selection and model inference never
   receive either key. Independent judgments can be prepared concurrently.
4. Do not repeat the live infer stage. Verify the dispatch ledger against
   the sealed output with scripts/sl6_verify.py. For offline review copy
   dev.json, dev-score.json, dev-support.json, blind/, gold.json,
   blind-support.json and reviews/ unchanged to a fresh SIX. Create an
   empty cards/ there. The evidence stage exports per-arm cited quotes
   separately because the same alias can denote different passages.
   Review complete path provenance and mark scope violations separately.
   Use the SL5 group format for asserted relationships. Use the original
   reserve order, never the alphabetized order of the source export.

```bash
python -m pytest -p no:cacheprovider -q tests/semantic_lifting
"$PILOT" -m scripts.sl6_verify
"$PILOT" -m scripts.sl6 evidence
"$PILOT" -m scripts.sl6 report
```

Verify blind-score.json and downstream.json against the original receipts.
Inspect unreachable versus omitted IDs, paired losses and invalid joins
before discussing subsequent qualification. Do not convert candidate
paths to statements in the World graph.
