# Carry an attack consequence through a paid sequence

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/999) ·
[Gold](../posture_sequences/README.md) · [Results](summary.json) ·
[Single catalog](../../../catalog.csv)

## Decision

Retain RulesEngine #159 unchanged. The sequence evaluator already
replaces the chosen recipient with the entire returned body. A later
strike therefore sees the originating child on that recipient. Keep
each observation and each answer bound to its use. Changing a previous
observation after the next roll request invalidates the answer.

The two controls exercised five orders. The three graph-only transfers
exercised thirteen. Each order ran against one and multiple recipients,
at five feet and printed normal reach or range, with a miss, critical,
early finish, immunity or oversized recipient. These eight cases per
order are targeted probes, not a Cartesian product. All 144 settlements
replayed with the same result. Each charged one parent action. No prefix
debited the ledger. There were 89 grants and 56 later attacks against
a prone recipient, 46 near and 10 farther away. Seven split cases
granted posture to two distinct targets. Multiple hits against one
prone target retained the original grant. The 108 refusals cover
stale revision, spent action, duplicate event, future use and
observation changes at two stages. All five earlier replay families
matched their trace digests across 345 installed programs.

Buddy still rejects a sequence grant. Collect contributions by child
and target, carry provisional posture into later target observations,
and commit all consequences with the same parent receipt. Do not
infer distance. Undo must restore the complete pre-action state.
No roster, catalog promotion or live execution credit in this study.

## Reproduce

Use the SRD 5.2.1 projection from RulesIngestion dcade8a, preflight
880e9f46, and the same pinned source checkout and environment as the
[Gold run](../posture_sequences/README.md). Set SEQ to that run's
output, CIROOT to the target-facts output, U to the Buddy checkout with
the pinned attack bundle and PROBE to the controls binary. The plan
pins the exact binary and repository trees. Use fresh output paths.

```sh
(cd "$E" && cargo build --offline --locked --features controls --bin composition-probe)
for seed in 17 93; do
  PYTHONHASHSEED=$seed python3 -m "${F//\//.}.posture_sequence_worker.study" "$OUT/$seed"
done
cmp "$OUT/17/summary.json" "$OUT/93/summary.json"
```

Receipts 32518468cbde1c220f9a1423 and a1a572b3541c51c555c9f768.
The comparison used the same compiled probe in both runs. The local
Rust checkout was the reviewed PR head with the same Git tree as
the pinned merge. Rebuilding with the lockfile preserved the binary digest.
