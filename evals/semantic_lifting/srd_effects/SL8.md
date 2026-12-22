# SL8 · Repeated names and semantic roles

[Registration](https://github.com/Drakosfire/DungeonOverMind/blob/f8976537/Research/preflight/sl8.md)
· [SL7 baseline](SL7-results.md) · [Inputs](roles.json) · [Freeze](roles-lock.json).

## Review map

1. scripts/sl8.py verifies the pinned 3B, 2M and 4F data, saved
   librarian choices, native registry and SL7 results. The role index
   uses this exact in-memory registry. The original registry stays intact.
2. semantic_lifting/roles.py resolves a name and requested role. A
   relationship request also carries a physical origin and relation.
   The result preserves alternatives and lists evidence IDs on the host.
   No name-only automatic choice. Withdrawal is simulated by excluding
   source keys or records at lookup. It does not test a full re-ingestion.
3. This SRD research adapter uses English headings, level and cantrip
   patterns, explicit definition lists, matching subject mentions and
   references to procedures. It does not use spell-name routes or page
   numbers. A glossary article and procedure may both be relevant.
   A held claim citing a parent and direct child can enter a procedure
   packet only if it names that subject in the clause. The original
   record and its competing candidates remain visible. Single-title
   librarian matches remain candidates. Class material requires a local
   mention. These conventions cannot establish general semantic identity.
4. scripts/sl8_stages.py records requested spell, reasons, candidate
   alternatives and witnesses in trace.json outside provider context.
   Delivery reuses SL7 source binding. Only repeated names gain role
   labels. Exact same input packets reuse original SL7 results, including
   judgments. Independent reviewers see changed claims with their own
   quotes. The model receives neither host keys nor scoring data.
5. scripts/sl8_verify.py compares packet and response integrity, metering,
   paired losses and fresh controls. The test set stays in original order.
   The extra downstream row at index 12 is the Darkvision development
   example from dev/15. Never add it to the twelve to inflate coverage.
   The explicit probes are evaluation fixtures, not lookup logic.

## Reproduce without inference

Use the [SL7 environment](SL7.md), with SEVEN still pointing to the
original SL7 root. EIGHT was scratch/sl8. For a separate replay copy
calls/, calls.lock, usage.jsonl, budget.sqlite, fresh.json and reviews/
into a fresh EIGHT. No live dispatch is required. The original reviewer
file fresh-original.json has physical-page prefixes. For fresh.json
only the numeric page prefix was split into its own field to match the
native key format. Do not revise expectations after scoring.

```bash
python -m pytest -p no:cacheprovider -q tests/semantic_lifting
"$PILOT" -m scripts.sl8 pack
"$PILOT" -m scripts.sl8 fresh
"$PILOT" -m scripts.sl8 report
"$PILOT" -m scripts.sl8_verify
```

Check packets.lock, dev-score.json, test-score.json, probes.json,
fresh-results.json and downstream.json against the originals. Warm
lookup timing is printed outside the deterministic files. No time
here measures a character sheet mutation, encounter update or cast.
