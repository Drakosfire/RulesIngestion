# Transfer to a selectable creature roster

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/960) ·
[Settlement](../component_worker/README.md) · [Catalog](../../../catalog.csv)

### Goal

Preserve the old roster by exact release while adding all proven typed
hits. Project the Priest Acolyte and Assassin first. Require all further
owners to pass the unchanged starting-stat checks. Reopen the graph and
compare installed decisions against both isolated worker measurements.

### Results

Ten of the 92 owners already have a roster entry. The Priest Acolyte is
one of them. The Assassin is new. All 82 new owners passed the original
AC and HP checks on the reviewed heading positions. The 234 owners
now supply 265 attack lines in 277 delivery modes. All 265 attempts to
substitute the owner failed even when recomputing the body digest.

Receipts `aec40c946f010f1498631f0f` and `d32067537df7e5e26e0ae27a`
agree on the graph, roster and summary. Selecting the original 169
programs and projecting their original actors reproduces the prior
release exactly. Carry the old graph digest and membership separately
from the new grants. A saved identity may select only its original
actions. Do not match names or update saved references on read.

The installed JSON-lines worker reproduced all four trace digests,
including 2,779 settlements and their retries plus 3,664 refusals.
Remain conservative about unverified traits and the other 164 printed
attacks. A successful worker result alone grants no live service credit.

### Reproduce

Use the [worker environment](../component_worker/README.md) and
DungeonOverMind b02c7ff7. Use fresh paths under the assigned Projects
directory. Build the installed binary with the controls feature.

```sh
export MVI="$ZZ/pre-component-roster.csv"
export MTENGINE=778a8b4d5fc7336b0d5b447e70af5328c65bfdc3
git show 04e7a8fe:evals/semantic_lifting/srd_effects/catalog.csv > "$MVI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.component_roster.study "$ZZ/typedRosterA$seed" || exit 1
  cmp "$ZZ/typedRosterA$seed/summary.json" "$F/component_roster/summary.json" || exit 1
done
for file in projection.gold owned_attacks.json
do
  cmp "$ZZ/typedRosterA17/$file" "$ZZ/typedRosterA93/$file" || exit 1
done
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --locked --offline --features controls --bin attacks) || exit 1
bundle="$ZZ/typed-install"
cp -a "$FCR/apps/live_control_server/services/attack_bundle" "$bundle"
cp "$ZZ/typedRosterA17/owned_attacks.json" "$bundle/"
sha256sum "$bundle/owned_attacks.json" | cut -d' ' -f1 > "$bundle/owned_attacks.sha256"
python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.component_roster.verify_install "$NWTARGET/debug/attacks" "$bundle"
```
