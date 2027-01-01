# Fixed counts inside a paid sequence

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/1002) ·
[Prior roster](../posture_sequence_roster/README.md) · [Single catalog](../../../catalog.csv)

All 181 parents were joined to the installed grants. Of 17 fixed mixes,
14 still lack a child. Unicorn has links without counts. Its reviewed
Hooves and Radiant Horn counts are one each. Xorn and Brown Bear already
have a single combination in Gold. Require the counts on child edges to
agree with that combination. Reordering needs explicit authorization.
A single list cannot establish free choice or even permission to reorder.

The Unicorn control adds two possible orders. With the reader frozen,
Xorn adds four (one Bite and three Claws), Brown Bear adds two (one Bite
and one Claw). The printed sentence checks the quantities independently.
Changing only relationships after the control produced two transfers.
Preserved all 528 programs, added three, refused 21 mutations and reopened
the projection. The eight orders are a combinatorial count. Worker replay,
legal early stops, one debit and live access need separate proof.

The initial experiment produced the same graph. After adding the
independent sentence and catalog checks the final receipts were
79e24575541149f0f5e3a4a6 and ee1ff5e30bc221b8d8c08f19.
Both projection and summary were byte-identical across seeds.

Use the parent study's [environment](../posture_sequences/README.md)
with the catalog at 5f30921c and this compiler. Keep CIROOT on the
earlier target facts, SEQ on the prior 528-program projection, and put
the matching 350-grant bundle in $Z/seqRosterA17. The gate compares the
original compiler tree to the baseline and separately pins the only
changed reader in the summary. Use a fresh output directory per seed.

```sh
export CIBUD=97be1ac1d268bb7e01ae3c6c92386a3ee6a194a3
for seed in 17 93; do
  PYTHONHASHSEED=$seed python3 -m evals.semantic_lifting.srd_effects.composition.foundations.sequence_quotas.study "$OUT/$seed"
done
cmp "$OUT/17/projection.gold" "$OUT/93/projection.gold"
cmp "$OUT/17/summary.json" "$OUT/93/summary.json"
```
