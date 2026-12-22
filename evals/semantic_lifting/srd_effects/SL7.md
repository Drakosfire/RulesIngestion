# SL7 · Reconcile occurrences before semantic lifting

[Principles](../../../Docs/Design/PRINCIPLES-Semantic-Lifting.md) ·
[Uncapped control](SL6-uncapped.md) ·
[Registration](https://github.com/Drakosfire/DungeonOverMind/blob/64e38ed9/Research/preflight/sl7.md)
· [Inputs](occurrences.json) · [Freeze](occurrences-lock.json).

## Review map

1. scripts/sl7.py verifies the existing SRD 3B and 2M snapshots,
   structural index, source-only expectations, cached SL6 controls,
   actual construction and provider route. No OCR or new document export.
2. semantic_lifting/occurrences.py uses native_evidence.construct and
   bind. Compare edition, export, physical page, occurrence key, offsets
   and exact quote digest. Keep aliases, candidate paths, rejected joins
   and physical locators on the host. The source record remains unchanged.
3. Candidate grouping is conservative. Require one consistent nearest
   candidate across all citations, a usable heading and a single physical
   title occurrence. Preserve ambiguous matches and uncertain paths.
   A continuation needs a 4F witness within the same native item, ordered
   non-overlapping spans and agreeing paths. Include the previous span as
   a separately bound quote. Preserve the original claim, including an
   unidentified subject. Supply a candidate heading and printed label
   alongside evidence. This associates passages for research only.
   It does not certify governing ownership. See [4F](../../../Docs/Research/Docling-SRD/GOAL-4F.md)
   and [2M](../../../Docs/Research/Docling-SRD/CONSOLIDATION.md).
4. scripts/sl7_stages.py replays the same U heading choices, including
   the seed, for all 36. The first of the twelve also receives the saved
   stress list as a packet check only. Score at exact passage locations
   using prior SL6 bundles plus independent alternatives solely for
   previously missing IDs. The visible label alone cannot earn a hit.
   Each panel separately measures delivered evidence. As in SL6, the
   twelve receive the unchanged proposal and audit calls, one attempt.
   All have a new packet format. No saved lifted response is interchangeable.
5. scripts/sl7_verify.py checks receipts, hashes, attempts, route, ledger
   and paired totals. Review generated groups against their own attached
   alias quotes using the [SL5 rules](SL5.md). Keep structural candidates
   out of admission, production retrieval and Combat execution.

## Private offline reproduction

Inherit the SL6 uncapped environment, including U. Set NATIVE to
the existing 2M-offline/inputs next to 3B-full-srd. SEVEN originally
points to scratch/sl7. Keep the research checkout and receipts in place.
The source stage exports only evidence for previously unsupported
requirements. The reviewer sees no selected packets or predictions.
The independently reviewed extra.json is pinned by digest. Never
replace missing support with a rule from memory.

For offline replay create a fresh SEVEN directory containing copies of
extra.json, calls/, calls.lock, budget.sqlite, usage.jsonl and reviews/
from the sealed run. Use the pinned Buddy interpreter and locked
dependencies. Keep the data private. Do not repeat inference.

```bash
python -m pytest -p no:cacheprovider -q tests/semantic_lifting
"$PILOT" -m scripts.sl7 pack
"$PILOT" -m scripts.sl7 report
"$PILOT" -m scripts.sl7_verify
```

Compare packets.lock, dev-score.json, test-score.json and downstream.json
against the originals. Use the directories dev/00–23 and test/00–11
in frozen panel order. The stress list, trace and original list are
distinct. Local trace rows provide the evidence for each alias, the
original proposal ID and additional continuation witnesses. Rejected
occurrence combinations appear in held.json. Repeated titles are held
in each trace even if some candidates would be useful.
