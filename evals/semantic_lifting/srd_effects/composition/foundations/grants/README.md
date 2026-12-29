# Grants, payment alternatives and recovery

[Party baseline](../party/README.md) · [Only catalog](../../../catalog.csv) · [Registration](https://github.com/Drakosfire/DungeonOverMind/pull/650) · [Evaluator](https://github.com/Drakosfire/RulesEngine/pull/101)

## Findings

Fern has one capability and three prices. The grant is evidence of access.
The account supplies stock. Both Druidic and Forest Gnome justify casting
with an available slot and using a ritual. Only the lineage supplies free uses.
A noncasting Fighter with that lineage keeps ritual and lineage access
without gaining a slot. Compare the complete consequence, operation, price
and elapsed requirement before merging offers. Keep the witnesses.

The first-level progression rows give two uses each for Second Wind and
Rage. The former rolls d10 and adds the class rank before the healing cap.
The latter requires the GM to assert no heavy armor and pays a bonus action
and one use. **Rage is partial.** Duration, extension, damage, restrictions
and resistance stay manual. A short rest restores one, a long rest fills.
Unknown is different from exhausted. A partial recovery needs an observed
starting amount. Full recovery can establish the first known balance.

The same frozen evaluator priced a deck hand at two and a mate at one
against a single crew balance. Three became one then zero. Scene completion
restored one. The host binds the account owner. This demonstrates a second
configuration offline. Buddy currently persists character accounts only.

Communication uses the existing SRD channel compiler. Keep the speech
component because verbal casting ends Hidden. The ten-minute effect
and extra ten minutes of ritual casting are separate clocks. Buddy records
GM-confirmed elapsed focus and projects the audible Beast rules. The GM
adjudicates audibility, conversations and answers. No travel or world
knowledge is inferred. The compiled profile covers the audited first-level
facts only. Class progression and species are explicit reviewed bindings.

## Reproduce

Use RulesIngestion with its locked dependencies, DungeonOverMind at the
registration above, RulesEngine 876c190f and the Buddy worker bundle.
Supply the original transfer17.gold from the party audit. The baseline
catalog is a temporary input to the gate. Do not maintain a second copy.

```sh
export PYTHONPATH="$PWD:$OVERMIND/Research/preflight"
d=evals/semantic_lifting/srd_effects/composition/foundations/grants
git show 7c8120a:evals/semantic_lifting/srd_effects/catalog.csv > "$OUT/baseline.csv"
for seed in 1 93; do
  PYTHONHASHSEED=$seed python3 "$d/build.py" "$GOLD" "$BUNDLE/standard.json" "$OUT/$seed" "$OUT/baseline.csv"
done
diff -qr "$OUT/1" "$OUT/93"
python3 "$d/replay.py" "$WORKER" "$BUNDLE" "$OUT/1"
```

Gate receipts b418fc804306aebec8ef1219 and c596a6105f3cb97ffa0002fe
used identical evidence. Four sources, five alternatives, four accounts,
six recovery rules. Deleting each of five required joins stopped compilation.
Both worker replays passed. The worker was built with locked dependencies,
controls enabled and the attacks binary. 103 library tests passed.
The final funding.json SHA-256 is
d047148f0a225444153b2a2b0fb13552bdd95cb7bbbb7d8dded10d4a91bca7b9.
No ingestion or model calls. No increase in complete spell count.
