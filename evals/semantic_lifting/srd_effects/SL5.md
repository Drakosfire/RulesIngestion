# SL5 · Blind transfer

See [baseline and environment](SL4.md), [manifest](transfer.json) and
[freeze](transfer-lock.json). The registration lives in DungeonOverMind
Research/preflight/sl5.md at 299a035e. The extractor freeze is ba58b2e.
This is a transfer study on automatic 3B evidence. Graph admission, live
effects and resolver changes remain on hold.

## Review map

1. scripts/sl5_transfer.py reuses the original discovery, validation and
   pilot. One shared librarian pass, then proposal and audit in each arm.
   A uses SL4 revision 6 including the compile check. B substitutes only
   the two downstream instructions in semantic_lifting/transfer.py. Both
   receive the same selected evidence, each audit sees its own proposals.
   The comparison measures the whole vocabulary and instruction change.
2. The pilot writes exclusive attempt markers and signature-checked cache entries.
   Do not rerun inference on these cases. Failures stay failures. A missing
   packet costs both arms a case. No reserve substitutions.
3. scripts/sl5_score.py verifies the seal and replays signatures offline
   before joining the independent inventory. Each private card carries
   the emitted assertions, alias quotes, relevant automatic quotes, packet
   overlap, required links and forbidden claims. Passage overlap alone
   does not establish support. Inspect the actual qualifying language.
4. For each arm, record groups as [zero-based assertion indices, disposition,
   required IDs, invented boolean, reason], plus forbidden boolean and gaps
   keyed by missing ID. Group duplicates, repeat an index to split independent
   assertions. Count exact repeated JSON once. Count citations per emitted
   reference before splits. Only accept with complete attached evidence.
   Record review, unresolved or reject with reasons. Assign earliest loss
   to evidence, discovery, representation or extraction. Keep control
   restraint and SL3 compilation separate from relationship accuracy.

## Local audit

Use the SL4 environment plus FIVE pointing at the host scratch/sl5 directory,
SL4 at scratch/sl4, and the pinned Buddy interpreter with the locked
graph dependencies. Keep the sealed run and reviews private. To reproduce
in a separate FIVE directory copy run, seeds.json, reserve.json, gold.json
and reviews unchanged. Only the digest of reserve.json is read.

```bash
python -m pytest -p no:cacheprovider -q tests/semantic_lifting
"$PILOT" -m scripts.sl5_score export
"$PILOT" -m scripts.sl5_score diagnose
"$PILOT" -m scripts.sl5_score report
```

Export and report are exclusive writes. The report uses the reviewed groups,
never model self-assessment. The provider receipt and attempt ledger are
local to run. Preserve them even if no valid candidate was returned.
