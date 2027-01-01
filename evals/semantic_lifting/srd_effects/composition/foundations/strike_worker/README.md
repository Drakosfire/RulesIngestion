# Owned attack replay

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/949) ·
[Compiler](../owned_strikes/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Verify payment, hit, miss, critical, range, fixed and rolled damage on
the two Skeleton deliveries. Freeze the worker. Exercise every other
eligible delivery and check refusal, mitigation and replay. Keep all
other actions and incomplete owner semantics held.

### Results

[RulesEngine #152](https://github.com/Drakosfire/RulesEngine/pull/152)
reuses the offer, contest and equipment impact path. An owned profile
supplies the complete printed numbers. An equipped weapon still needs
character-derived numbers. Treating the printed bonus as an ability
would invent the applicability of other effects. Reject unresolved
contributors until their semantics are available.

Receipts e4f1a0bc7e9258accc8eb04c and c38248071e4ffd053062e8ba
agree in opposite order. Both Skeleton controls passed first. Without
changing the worker, all 167 further profiles passed. That covers 169
attack lines on 152 owners, with 12 dual deliveries for 181 modes.

- 2,011 settlements each debit once and replay identically. These
  include 362 misses and 362 critical hits. Damage used 1,356 rolls,
  167 printed averages and 126 fixed results. A critical doubles the
  dice here. It does not double fixed damage or accept a normal average.
- Each mode covers resistance, vulnerability, immunity, temporary HP
  and a monster reaching zero. Twenty also exercised long range.
- 2,896 refusals cover invalid state, ownership, payment, range,
  stale or surplus answers and invalid rolls. An extra answer after a
  fixed result is invalid even when there was no damage prompt.

The host still owns the actor binding, revision, turn, eligibility and
observed target. Pure replay proves no persistence or live availability.
The catalog preserves the construction checkpoint and appends replay
evidence. All 260 excluded attack lines stay out. Whole monsters
remain unassessed.

### Reproduce

Generate the [compiler outputs](../owned_strikes/README.md) first.
Use DungeonOverMind 44e520ca with its registered gate, RulesEngine
97544693 and the same Buddy checkout as the compiler. Run in
RulesIngestion using unused output names on Projects.

```sh
export DUNGEON_RESEARCH_ROOT="$M" NSF="$F/owned_strikes"
export NWPROOF="$ZZ/strikesD17" NWI="$ZZ/pre-strike-worker.csv"
export PBENGINE=6a98b27925b3fed5f653fdfda6cbdd074210bbbd
export NWTARGET="$ZZ/strike-target" CARGO_INCREMENTAL=0
git show 7d9b7542:evals/semantic_lifting/srd_effects/catalog.csv > "$NWI"
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --locked --offline --features controls --bin composition-probe) || exit 1
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.strike_worker.study "$ZZ/strikeWorkerA$seed" || exit 1
  cmp "$ZZ/strikeWorkerA$seed/summary.json" "$F/strike_worker/summary.json" || exit 1
done
cmp "$ZZ/strikeWorkerA17/worker.sha256" "$ZZ/strikeWorkerA93/worker.sha256"
```

The local binary fingerprint was
`1149ac9342bf72dff555a1d30425b03727d248cebff19a867ab8c463495d0172`.
Compare the two local fingerprints to verify the freeze. Compare trace
digests across builds since build directories can change debug bytes.
