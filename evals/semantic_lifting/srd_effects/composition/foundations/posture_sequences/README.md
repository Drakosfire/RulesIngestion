# Conditional strikes inside Multiattack

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/998) ·
[Installed target facts](../roster_target_facts/README.md) ·
[Single catalog](../../../catalog.csv) · [Results](summary.json)

The program count rose from 523 to 528. The existing repeat and
free-choice readers accepted two controls and three graph-only transfers.
No compiler, engine or Buddy changes. No new installed grants yet.

| Source | Role | Orders |
| --- | --- | ---: |
| Water Elemental | Repeat control | 1 |
| Stone Giant | Choice control | 4 |
| Ankylosaurus | Repeat transfer | 1 |
| Earth Elemental | Choice transfer using existing options | 4 |
| Djinni | Three independent choices | 8 |

Rejoining 1,336 occurrences to their owners found 429 strikes, 283
installed, and 181 sequences, 62 installed. Of ten parents affected by
the posture work, four still lack a sibling. Ettin needs Morningstar,
Hill Giant needs Trash, Giant Crocodile and Tyrannosaurus need Bite.
Brown Bear has both children but requires exactly one of each. The
admission screen excludes pairs before enrichment. The free-choice
reader cannot enforce quotas. Do not encode a pair as two unrestricted
choices. The 33 negative checks exercise changed links and program
bindings, not arbitrary source falsification.

The host currently refuses a grant from a sequence. Replay repeated
and split targets, a miss, immune and oversized targets, and a hit
followed by an observed near or distant strike. Check per-strike child
identity and suppress duplicate posture. Keep one parent payment,
cancel without residue and undo together. No live credit until verified.

## Reproduction

SRD 5.2.1, RulesIngestion bda0ac6, DungeonOverMind 486e8428.
Use the pinned catalog at this revision. Set R to this checkout, F
to evals/semantic_lifting/srd_effects/composition/foundations, NSA
to the printed attack output and CIROOT to the target facts output.
Set E and U to the RulesEngine and Buddy repositories. Include R and
DungeonOverMind/Research/preflight on PYTHONPATH. Use fresh output
directories on the assigned scratch volume.

```sh
export CIENG=c67cc46aa3faabe14bba6c2959dde1c4d0c49d73
export CIBUD=1a6291e236f6eb53546bad4bfd7c339acf1a97a0
for seed in 17 93; do
  PYTHONHASHSEED=$seed python3 -m "${F//\//.}.posture_sequences.study" "$OUT/$seed"
done
cmp "$OUT/17/summary.json" "$OUT/93/summary.json"
cmp "$OUT/17/projection.gold" "$OUT/93/projection.gold"
```

Receipts 2f0e5a9fcc767cb148c7a567 and 05eb560750e4408282146cf8
produced identical bytes. Seed 93 reverses transfer entry traversal.
The first exploratory pass counted only the ten dependent positions.
The final pass recomputes eligibility across the entire population.
