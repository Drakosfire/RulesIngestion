# Settle one typed hit

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/959) ·
[Worker](https://github.com/Drakosfire/RulesEngine/pull/154) ·
[Compiler](../strike_components/README.md) · [Catalog](../../../catalog.csv)

### Goal

Settle every newly constructed attack, preserve the earlier 169 profiles,
and distinguish isolated worker evidence from an installed action.
Freeze after the Priest Acolyte and Assassin. Exercise the other 94 with
the same binary, grant, ledger, decision and allocation boundaries.

### Results

Receipts `bd65e7320024c65eae25036f` and `c92a7aacc472d73a92c81dc8`
matched under reversed traversal. All 96 offers across 92 owners settled
and replayed eight cases apiece. The 768 settlements cover a miss,
ordinary rolls, a natural 20, printed averages, a first average followed
by a roll where available, resistance plus vulnerability, immunity and
a lethal hit. Every settlement spends one action. The four fixed
components reached 28 hit cases without a prompt.

The 768 refusals cover a foreign grant, exhausted action, stale revision,
an average on a critical, an extra die on the last roll, changed state,
an extra answer and an adjustment without a damage type. A request
with incomplete choices returns only the bound question. Each question
includes the physical order and type. Repeated types accumulate before
mitigation. HP, temporary HP and life receive one allocation. The Rust
unit test with repeated types and a multiplier of three exercises a
combination absent in the 96. Critical rolls retain each modifier once.

The original scalar replay reproduced both saved result digests over
2,011 settlements and 2,896 refusals. No installed roster, player
resolution, targeting or complete monster credit follows from this
measurement. 164 printed attack lines still need additional semantics.

### Reproduce

Use the [construction environment](../strike_components/README.md) and
DungeonOverMind 5d1df1d8. Set E to the merged RulesEngine revision 778a8b4d.
Use unused private output names under the assigned Projects directory.

```sh
export MXPROOF="$ZZ/typedHitsA17" MXWBASE="$ZZ/pre-typed-worker.csv"
git show dde06188:evals/semantic_lifting/srd_effects/catalog.csv > "$MXWBASE"
export NWTARGET="$ZZ/typed-probe" CARGO_INCREMENTAL=0
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --locked --offline --features controls --bin composition-probe) || exit 1
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.component_worker.study "$ZZ/typedWorkerA$seed" || exit 1
  cmp "$ZZ/typedWorkerA$seed/summary.json" "$F/component_worker/summary.json" || exit 1
done
```
