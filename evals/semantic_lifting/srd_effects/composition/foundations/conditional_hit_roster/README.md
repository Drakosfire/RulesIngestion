# Conditional grants on the installed creature roster

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/992) ·
[Worker](../conditional_hit_worker/README.md) · [Single catalog](../../../catalog.csv)

The two controls and all 16 transfers brought the roster to 345 actions
on 246 owners. Twelve owners needed starting values. The printed values
are checked against the AC and HP labels at the definition heading.
Adding these facts preserved every program and hold on reopening.
18 changes of owner with freshly computed program digests failed.
The earlier 169, 265, 313 and 327 action releases reconstruct exactly.

Installed replay reproduced all five pairs of trace digests, including
297 new settlements and 108 new refusals. The final column is replays.
For conditional hits it includes refusals. Older groups repeat just
settlements. Do not add these as if they were all paid attacks.
A first dry run pointed the reference hash at the new worker instead
of the earlier comparison. The gate caught this before construction.
Keep the plan's reference and baseline distinct when adapting a runner.

Most existing owners have no structured size. Bind verified target
facts separately from starting values. No live or whole-monster credit.

## Reproduce

Use the linked worker environment with DungeonOverMind ceabac3a and
CFENGINE aab38150bf7de28a57425624ba461cadfbe8549c. Use fresh output paths.

```sh
set -e
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --offline --locked --features controls --bin attacks)
for seed in 17 93
do
 PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.conditional_hit_roster.study "$ZZ/installPosture$seed"
 cmp "$F/conditional_hit_roster/summary.json" "$ZZ/installPosture$seed/summary.json"
done
cmp "$ZZ/installPosture17/projection.gold" "$ZZ/installPosture93/projection.gold"
bundle="$ZZ/posture-bundle"
cp -a "$FCR/apps/live_control_server/services/attack_bundle" "$bundle"
cp "$ZZ/installPosture17/owned_attacks.json" "$bundle/"
sha256sum "$bundle/owned_attacks.json" | cut -d' ' -f1 > "$bundle/owned_attacks.sha256"
python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.conditional_hit_roster.verify_install "$NWTARGET/debug/attacks" "$bundle"
```

Receipts 3005f51164770f7d5e39dfda and 56f0d83c8324d326cbf5df42.
