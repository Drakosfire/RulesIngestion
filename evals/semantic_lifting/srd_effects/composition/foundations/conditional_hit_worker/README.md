# A condition from an attack remains a separate contribution

[Gate](https://github.com/Drakosfire/DungeonOverMind/pull/989) ·
[Graph](../conditional_hits/README.md) ·
[Worker](https://github.com/Drakosfire/RulesEngine/pull/158) · [Catalog](../../../catalog.csv)

Wolf and Stone Giant went first. The same binary handled the other
16 programs. Across 108 size observations 72 qualified and 36 did not.
For each profile, damage immunity allowed the posture change and
condition immunity prevented it without removing the damage.
Miss, critical, death, opposition and resistance are separate controls.
108 invalid or stale inputs held. The 63 follow-ups used the resulting
body with near, far where in range, source and opposed posture.
All 405 responses replayed exactly. All earlier trace sets matched
for 327 grants across four generations.

Bind the observed property and immunity before asking for dice. Changing
even an equivalent size invalidates an old answer. A surviving recipient
keeps the installed grant key independently of life and damage. Its
definition supplies the threshold for later attacks through the same
comparison as an area condition. Reapplying does not stack. The host
must supply an actual near or far observation when range alone cannot
decide it. Preserve existing movement and stand costs on projection.
This proof includes no installation, standing UI or live credit.

## Reproduce

Use the [graph environment](../conditional_hits/README.md) with
DungeonOverMind eac7f750, RulesEngine aab38150 and CBENGINE ad2e9a79,
CCMERGE a883dc08. Set CEOUT to the compiler output directory.

```sh
set -e
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --offline --locked --features controls --bin composition-probe)
for seed in 17 93
do
 PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.conditional_hit_worker.study "$ZZ/conditionalReplay$seed"
 cmp "$F/conditional_hit_worker/summary.json" "$ZZ/conditionalReplay$seed/summary.json"
done
cmp "$ZZ/conditionalReplay17/worker.sha256" "$ZZ/conditionalReplay93/worker.sha256"
```

Receipts 4dc12108e64c8864516682e1 and 2d1e0d55716a3b6b0fac6598.
