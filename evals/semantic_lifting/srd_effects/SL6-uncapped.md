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

## Results · delivery limits changed the ranking

The original delivery policy suppressed recoverable evidence. With the
original heading choices, removing the host checks alone recovered all
52 requirements lost to rejection on the 24 development cases and all
six on the twelve comparison cases. Neither the two-hop traversal nor
the printed-name expansion was needed to recover those particular
requirements. The new comparison still fails qualification.

| Development selector | Available hits / 162 | Complete / 24 | Hard stops | Evidence bytes |
|---|---:|---:|---:|---:|
| Original A | 107 | 15 | 7 | 617,229 |
| H saved headings | 159 | 21 | 0 | 5,608,779 |
| U fresh uncapped | 159 | 21 | 0 | 5,885,041 |
| B graph, either run | 104 | 10 | 0 | 186,057 |
| C original | 154 | 21 | 0 | 2,965,541 |
| C uncapped | 154 | 21 | 0 | 2,995,380 |

H and U each covered 159/176 overall. The revised librarian wins the
original complete-case tie-break on hits. C was retained on the twelve
for comparability. H and U had identical per-requirement evidence hits
across both panels even though fresh headings changed most packets.

| Twelve original comparison cases | Available / 72 | Complete packets / 12 | Evidence bytes | Lifted / 74 | Complete safe cases / 12 | Inventions |
|---|---:|---:|---:|---:|---:|---:|
| A original | 62 | 8 | 370,825 | 57 | 5 | 1 |
| H saved headings | 68 | 9 | 1,237,772 | 60 | 6 | 1 |
| U fresh uncapped | 68 | 9 | 585,163 | 57 | 5 | 4 |
| C original | 68 | 8 | 1,871,219 | 38 | 5 | 3 |
| C uncapped | 68 | 8 | 1,872,068 | 38 | 5 | 3 |

H restored Glibness (three supported links, complete control). Animal
Friendship regained three evidence requirements but no fully supported
extraction in H. U extracted two there. U gained a complete Inflict
Wounds and lost Guiding Bolt. U also included a consequential addition
on Glibness despite covering its three required links. H completed 4/10
positive chains and 2/2 controls. U completed 4/10 and 1/2, matching
original A counts. Uncapping C added three rows to Sanctuary and
changed neither coverage nor safe completion. Every other C output
on the twelve was reused.

H had 213/221 supported assertions and 303/303 valid references. U had
254/264 and 339/339. Uncapped C had 132/138 and 159/159. The 94.4%
available coverage and 9/12 complete packets for either librarian fall
short of 95% and 85%. All nine original hard stops disappeared.
C still contains the six known unsupported path pairs because its
traversal and delivered prefix were preserved. Librarian owner crossings
were not separately enumerated, as in SL6. Do not infer zero from valid
references. No promotion or production changes.

Use H to diagnose the host restriction. U changed prompt wording and
resampled both discovery and changed downstream requests. A single run
cannot identify which caused the extra mistakes. Keep the prior SL6
results as historical evidence, and use this comparison before attributing
the earlier gap to a missing discovery capability.

## Receipts

Registered in DungeonOverMind #191. Runner frozen at 749081f and merged
in RulesIngestion #75. 24 fresh development librarian calls, 12 comparison
librarian calls, 15 new proposal/audit pairs (two H, twelve U, one C).
Three separate reviewers each judged four cases using the original
assignment. No retries or provider failures. Largest input 230,456 tokens.
1,215,903 uncached input, 134,016 cached, 35,501 output. Reported
$0.12998979504, ledger $0.129989808, summed provider latency 166.417 s.
This is incremental spend including the diagnostic and comparison.

- Run af523e39d348b080b6b66577, export efc33d637ba381868d226c80, score bc39131a705103cf2a7bb13e
- Offline export 6fc08fa77d758c684e039dcf and report 725ec04aad406f454682b69f reproduced all three score files byte for byte.
- Seal SHA256 `b11e3df672610bd969b7d53db75549e519b150c43be9e0ded8f2efe9ff16f59f`
- Downstream SHA256 `84f2e84ae47f44aff98445131a2776ba3da5da57643945a94e6f4ec0e0fc14a0`
