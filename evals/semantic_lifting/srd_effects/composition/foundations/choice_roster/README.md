# Install complete attack choice sets

[Gate](https://github.com/Drakosfire/DungeonOverMind/pull/982) ·
[Worker proof](../choice_worker/README.md) · [One catalog](../../../catalog.csv)

Fourteen free-choice parents join 313 unchanged grants on the same 234
owners. Bandit Captain and Drider exercise both counts. Twelve transfers
passed after freezing the worker. All 14 rehashed substitutions of a
foreign child failed. A first preflight caught a mistakenly repointed
reference digest before construction. The earlier worker summary remains
the frozen reference and the choice result is the new baseline.

Rebuilding older rosters from just individual profiles loses earlier
parents. Reconstruct the complete roster from the graph, restrict the
actions to each historical grant set, restore its graph pin and include
only preceding history. All 169, 265 and 313 action releases matched
byte for byte. Changing any actor metadata would invalidate that proof.

All four sets replayed through the installed stdin worker. Across 327
actions we checked 3,475 paid settlements, their deterministic replays
and 4,936 refusals against the four earlier trace pairs. This proves
installation. Buddy still owns authorization, persistence and UI. No
complete statblock or unverified order gains credit.

### Reproduce

Use the linked worker environment and DungeonOverMind 5bae4ced. Use fresh
private output paths and a copy of Buddy's pinned bundle.

```sh
set -e
export CBENGINE=ad2e9a79ecf3bd7156530866b95baccd544d7438
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --locked --offline --features controls --bin attacks)
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.choice_roster.study "$ZZ/installChoices$seed"
  cmp "$ZZ/installChoices$seed/summary.json" "$F/choice_roster/summary.json"
done
cmp "$ZZ/installChoices17/owned_attacks.json" "$ZZ/installChoices93/owned_attacks.json"
mkdir "$ZZ/choiceInstalled"
bundle="$ZZ/choiceInstalled/bundle"
cp -a "$FCR/apps/live_control_server/services/attack_bundle" "$bundle"
cp "$ZZ/installChoices17/owned_attacks.json" "$bundle/"
sha256sum "$bundle/owned_attacks.json" | cut -d' ' -f1 > "$bundle/owned_attacks.sha256"
python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.choice_roster.verify_install "$NWTARGET/debug/attacks" "$bundle"
```

Receipts cdfc52d3b30ef9d206bc1c49 and 88c305e5aafc8c17be022980.
