# H4 · Shared semantic graph

[Acceptance and scope](https://github.com/Drakosfire/DungeonOverMind/blob/c93e5729/Research/preflight/srd-foundation.md).
Run from RulesIngestion with the existing [composition controls](../README.md).
Use native revision 5 as A and the saved check-17 result as BASE.
Set DM_SOURCE to a DungeonMind checkout at 9f7a488 and put its src first
on PYTHONPATH. Its vNext record validator is optional to the portable
package and required for this qualification. The regular ingestion pin
54a419f lacks AssertionV2 and validate_record_graph. No pin or World
migration. Use the original controls-only binary at RulesEngine 4420385
as COMPOSE_BIN. The plan pins the exact executable. A different build
requires a separately reviewed registration. Keep outputs local.

    python -m scripts.foundation_study "$A" "$BASE"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.foundation_study "$A" "$BASE" "$OUT/graph-$seed"
    done
    cmp "$OUT/graph-17" "$OUT/graph-71"

Receipts 220a405b077845be506e21a9 and 78223cb78507f29971c3ec28 produced
identical 38,622,270-byte revisions with SHA-256
7b746a58b02ffed4e342f6518b41299cb3dda09fffb73d18e990a44a95099c95.
First run used the staged module with the plan location supplied. Second
used the installed repository path. Four Buddy-shaped assertions survived
vNext validation. Denying GM access blocked a complete fixture read.
All 5,579 native nodes and 28,372 ordered relationships survived,
including 32 triples with distinct qualifiers. Eight reaction edges are
additional. Raw PDF citations stay separate from verified compiler units.
Only the reopened revision fed the compiler. All five programs, proof
records and links matched byte for byte and all 42 replay checks passed.
No inference calls. This proves offline transport and structural conformance,
not a persisted DungeonMind server read or broader spell coverage.
