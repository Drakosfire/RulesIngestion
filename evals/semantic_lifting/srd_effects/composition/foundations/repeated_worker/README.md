# Repeated offer execution

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/967) ·
[Graph](../repeated_offers/README.md) ·
[RulesEngine](https://github.com/Drakosfire/RulesEngine/pull/155) ·
[Single catalog](../../../catalog.csv)

### Goal and outcome

Execute a bounded child grant through the existing attack resolver.
Preserve individual prices and all earlier standalone decisions. The
parent charges once after its last use or explicit early finish. A miss
uses one opportunity. Continue returns provisional strikes and remaining
uses without a changed ledger. A canceled sequence commits nothing.
The host must still prove persistence, reload, Undo and presentation.

The first two offers passed 14 settlements and 26 refusals. After freezing
the binary the other 46 passed 322 settlements and 598 refusals. Across
the 48 we repeated each settlement byte for byte. Seven scenarios cover
a shared target with temporary HP, split targets, a miss followed by a
hit, early finish, a critical followed by normal rolls, resistance on
one recipient and switching after a lethal hit. Thirteen refusals per
offer include a changed earlier miss, reusing an answer on another
target, stale turn and version inputs, a dead target, insufficient
payment, missing ownership and too many attempts.

Keep the program, target observations and prior answers in the prompt
identity. Including future targets in earlier prompts would invalidate
a valid roll when the GM chooses the next target. Omitting earlier
outcomes would let a roll from a different history survive a correction.
Replay each prefix from the original state. Trust only the returned
settlement. Preserve the earlier 169 scalar and 96 mixed attack traces
in their original program sets because the set itself participates in
the prompt identity.

### Reproduce

Use [the compilation environment](../repeated_offers/README.md).
MQOUT contains the verified parents and reopened graph. MVOUT supplies
the original typed roster. Keep the earlier source documents private.
Use RulesEngine e82777bf for the candidate and keep MTENGINE at
the registered predecessor. Use DungeonOverMind 556d233f or later.

```sh
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --offline --locked --features controls --bin composition-probe) || exit 1
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.repeated_worker.study "$ZZ/replay$seed" || exit 1
  cmp "$F/repeated_worker/summary.json" "$ZZ/replay$seed/summary.json" || exit 1
done
cmp "$ZZ/replay17/worker.sha256" "$ZZ/replay93/worker.sha256"
```

Receipts 4b98095c084c515146981403 and 058c8f26f507130148c55244.
The frozen probe produced identical summaries on both traversals.
No model calls. No installed or live credit from this test.
