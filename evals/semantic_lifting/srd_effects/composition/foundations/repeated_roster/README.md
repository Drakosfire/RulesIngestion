# Install repeated actions with their children

Reopen the reviewed graph and compare all 48 parent rows and 265 child
programs against the worker inputs before projecting the action list.
Both established releases reconstruct byte for byte. Each attempted
substitution of a different creature's child failed, even when both
digests were recomputed. All 313 grants belong to the same 234 owners.

Use the [worker environment](../repeated_worker/README.md) with
MRENGINE=e82777bf19f67eac50a92ca889b7ffa6b36aff6b and DungeonOverMind
7971aeee or later. Build RulesEngine 65ab1e1b with the controls feature.
Use a clean disposable output directory under the approved scratch root.

```sh
set -e
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --offline --locked --features controls --bin attacks)
module=evals.semantic_lifting.srd_effects.composition.foundations.repeated_roster
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m "$module.study" "$out/$seed"
  cmp "$F/repeated_roster/summary.json" "$out/$seed/summary.json"
done
cmp "$out/17/owned_attacks.json" "$out/93/owned_attacks.json"
cp -a "$FCR/apps/live_control_server/services/attack_bundle" "$out/bundle"
cp "$out/17/owned_attacks.json" "$out/bundle/"
sha256sum "$out/bundle/owned_attacks.json" | cut -d' ' -f1 > "$out/bundle/owned_attacks.sha256"
python3 -B -m "$module.verify_install" "$NWTARGET/debug/attacks" "$out/bundle"
```

Receipts bc1637dc6bc5338d9fd99bc9 and 508849b67bc950824a1bbe9c.
Installed replay matched the 2,011 single-type, 768 mixed-type and 336
repeated settlements and their negative controls. The stored release
determines which actions are available. Historical subsets need their
own history prefix in the digest. The later release must never extend
an earlier grant silently. Host persistence and live play remain separate.
