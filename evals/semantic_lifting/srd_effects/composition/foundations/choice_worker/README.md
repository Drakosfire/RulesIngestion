# Choosing an attack on each use

[Preflight](https://github.com/Drakosfire/DungeonOverMind/pull/980) ·
[Graph](../choice_offers/README.md) ·
[Worker](https://github.com/Drakosfire/RulesEngine/pull/157) ·
[Catalog](../../../catalog.csv)

Bandit Captain and Drider covered 12 orders. With the binary frozen, 12
more parents added 60 orders. Every order settled five times with one
payment each, against one recipient, split, after a miss, with a critical
and on explicit early finish. All 360 repeated byte for byte. Nine
adversarial cases per order held, including a changed answer context
from a preceding choice. The 313 earlier actions retained all replay
digests. Reversing traversal reproduced the summary and binary digest.

An attack bonus cannot identify a choice. Bind the selected program key
into the answer context before each roll. Check every allowed child on
load and require an explicit selection on each use. A foreign, missing
or stale alternative invalidates the entire offer. The host must retain
the prefix and its observations without paying until settlement.
Installation, UI, quotas and replacements need separate evidence.

### Reproduce

Use the linked graph environment and private inputs with DungeonOverMind
1499dc34 and RulesEngine ad2e9a79. Keep MUENGINE pinned as above.

```sh
set -e
export CAOUT="$ZZ/choices17"
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --offline --locked --features controls --bin composition-probe)
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.choice_worker.study "$ZZ/choiceReplay$seed"
  cmp "$F/choice_worker/summary.json" "$ZZ/choiceReplay$seed/summary.json"
done
cmp "$ZZ/choiceReplay17/worker.sha256" "$ZZ/choiceReplay93/worker.sha256"
```

Receipts 655ff68323eebbcfe1cfdf0c and b328d78370c15ef113ff370c.
