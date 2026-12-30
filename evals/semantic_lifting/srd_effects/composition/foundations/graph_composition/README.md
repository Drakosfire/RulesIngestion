# Whole-program parity on one graph

[Single catalog](../../../catalog.csv) · [Frozen failure](../grant_reconciliation/README.md) · [Paired result](summary.json)

## What broke

The frozen reader reconstructed 174 common programs on the equipment
parent and 173 after actor binding. Longstrider's closed effect reader
treated class membership as a new consequence. The definition pass added
title witnesses. Exact field checks rejected fourteen more spells and
Color Spray returned a different body. Component, advancement, feature
and locator passes retained that same set of 159. The attempted menu
join then lost Attack. Its native role map rejected multiple providers
of one ordinary form. Twelve green binding controls had missed all of this.

## What changed

A spell effect view validates the heading shape and pairs a candidate
with exactly one non-preparation membership witness at the right class
and tier. Actor binding and indexing still see the original graph.
Unknown mechanical fields survive into the strict readers. No special
case for a class or spell is needed. Native offers partition menu edges
only after matching the named form and every declared provider exactly.
Every removed provider on the shared root blocks the offer. An extra
edge, orphan, duplicate or missing provider cannot silently pass.

The same 174 program bodies now compile on the parent, six successors
and the reopened join. The join preserves the locator graph's entire
compiled result, including refusals and proofs. Thirteen program proofs
differ between the parent and final graph. Their executable bytes agree.
Both historical overlays independently reproduce the installed files.
Joined menu and funding bodies agree after accounting for the changed
proof and its enclosing digest. Never substitute these for installed pins.

## Count executions separately from program hashes

- 165 constructed spells and the partial Sunburst have common bodies.
- Eight other bodies include five gear entries, Attack and two grants.
  The four light items and Attack are partial. Six partial rows across
  both groups remain partial.
- 171 hashes agree with the earlier catalog column. The earlier Attack
  value identifies the entire standard menu. The two original directive
  proofs predate [equipment transfer](../../equipment/README.md). All
  three joint bodies match the equipment transfer and installed immediate
  bundle. Retain both receipt identities.
- The installed host replays twelve synthetic accepted sheets and 71
  provider tests. The joined graph reproduces their binding metadata.
  This does not establish new live Combat operations. No deployment,
  graph promotion or newly completed spell.

Always compare the entire common body set when adding graph annotations.
Compare to independent receipts too. Recompiling the parent with the
same changed reader alone would miss a regression shared by both runs.

## Replay

Use the [prior comparison environment](../grant_reconciliation/README.md#replay)
with DungeonOverMind at a638d04f and the compiler from this study.
Keep GOLD at equipment transfer, RELEASE at actor binding and GI at
the pre-comparison catalog. Set OUT to the private directory used for
the [definition](../definitions/README.md) and subsequent projections.

```bash
export DG="$OUT/17/projection.gold" LG="$OUT/cc17/projection.gold"
export CG="$OUT/lv17/projection.gold" SG="$OUT/feature17/projection.gold"
export HG="$OUT/sl17/projection.gold" GOLD RELEASE GI
d=evals/semantic_lifting/srd_effects/composition/foundations/graph_composition
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/gc$seed" || exit 1
  cmp "$OUT/gc$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/gc17/projection.gold" "$OUT/gc93/projection.gold"
python -m pytest -q tests/semantic_lifting/test_{ordinary,spell_view,h4_graph_composition}.py
```

Keep raw graphs, accepted records and test outputs private. For the
original negative replay use RulesIngestion bf74877. The negative
control deliberately refuses a reader that has since been fixed.
